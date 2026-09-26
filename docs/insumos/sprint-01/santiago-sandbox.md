# SP1-A07 - Investigación del entorno aislado de ejecución

- **Responsable:** Mauricio Santiago de Luis
- **Fecha de investigación:** 2026-09-26
- **Estado:** propuesta para la decisión del equipo. No habilita todavía la ejecución de código de usuarios.
- **Alcance que respalda:** RNF-01, RF-20, RF-22 y RF-23.

## Problema y criterio de seguridad

Sentinels recibirá código Python de terceros. Un análisis estático puede leer esos archivos, pero
una prueba, una medición o la validación de un `diff` puede ejecutarlos. Por ello, ese código no debe
correr dentro del proceso de FastAPI, del proceso web, ni en la máquina de desarrollo de un integrante.

El objetivo operativo es un entorno desechable que no tenga red, no comparta el sistema de archivos
del servidor, limite CPU, memoria, procesos y tiempo, y se destruya al terminar, tanto si la prueba
pasa como si falla. Ninguna alternativa convierte código no confiable en código seguro; se emplean
capas de contención y se mantiene el alcance del proyecto deliberadamente pequeño.

## Opciones comparadas

| Opción | Aislamiento y controles | Ventajas para Sentinels | Riesgos, costo o dificultad |
|---|---|---|---|
| Docker Engine endurecido (`runc`) | Namespaces y cgroups; `--network none`, límites de CPU/memoria/PID, sistema de archivos de solo lectura, usuario no privilegiado y eliminación al terminar. | Es compatible con el ADR-0001, con Python/pytest y con el conocimiento esperado del equipo. Es el camino más corto para demostrar RNF-01 durante el curso. | El contenedor comparte kernel con el host; una configuración descuidada, una imagen vulnerable o montar el socket de Docker puede permitir una fuga. Requiere un host Linux separado del API y configuración explícita: Docker por defecto no impone límites. |
| Docker con runtime gVisor (`runsc`) | Mantiene el formato OCI de Docker, pero intercepta llamadas al sistema mediante un kernel de aplicación por sandbox. Se conservan los controles de la opción anterior. | Añade una frontera de defensa útil ante una posible fuga de contenedor sin cambiar el contrato de trabajos. Puede adoptarse posteriormente si el host y la compatibilidad lo permiten. | Mayor complejidad de instalación y depuración; algunas llamadas al sistema o dependencias de pruebas pueden comportarse distinto. Debe validarse con el corpus antes de activarlo. |
| MicroVM Firecracker | Una microVM basada en KVM, con kernel invitado, límites de vCPU/RAM y más separación respecto del host. | Es la opción más fuerte de las tres para ejecutar trabajo de varios usuarios y está pensada para entornos multi-tenant. | Necesita host Linux con KVM, imágenes de kernel/rootfs, red y ciclo de vida de microVM. Es demasiado trabajo y riesgo de operación para los diez sprints; no es compatible por sí sola con una capa gratuita sencilla. |

Fuentes técnicas: [Docker: límites de recursos](https://docs.docker.com/engine/containers/resource_constraints/),
[Docker: ejecución y límites](https://docs.docker.com/engine/containers/run/),
[gVisor: arquitectura](https://gvisor.dev/docs/) y [Firecracker: diseño](https://github.com/firecracker-microvm/firecracker/blob/main/docs/design.md).

## Recomendación

Se recomienda implementar primero un **worker de sandbox en un host Linux separado**, con un
contenedor Docker endurecido por trabajo. Es consistente con ADR-0001 y ofrece la ruta viable para
cumplir RNF-01 en el curso. FastAPI crea un trabajo con identificador y recibe solo el resultado; el
worker, no el API ni la interfaz, es el único proceso autorizado para arrancar contenedores.

El equipo debe tratar gVisor como una mejora posterior, no como requisito de Sprint 1: se adopta
solamente si el corpus de pruebas funciona y el host de despliegue lo soporta. Firecracker se reserva
para una evolución posterior; no se propone durante este proyecto escolar.

Mientras el worker y sus pruebas no existan, `SANDBOX_ENABLED=false` permanece obligatorio. Una
solicitud de ejecutar o medir código debe responder «no se pudo validar»; nunca se simula un resultado.

## Perfil mínimo del contenedor propuesto

Los valores son un punto de partida que debe medirse con el corpus, no garantías universales.

| Control | Configuración inicial | Motivo |
|---|---:|---|
| Red | `--network none` | Evita descargas, exfiltración y acceso a servicios de red. |
| CPU | `--cpus=0.50` | Limita el impacto de cómputo intensivo. |
| Memoria y swap | `--memory=512m --memory-swap=512m` | Contiene el consumo de RAM y evita ampliar el límite con swap. |
| Procesos | `--pids-limit=64` | Reduce bombas de procesos. |
| Tiempo | watchdog externo de 20 s por trabajo | Detiene bucles infinitos aunque el proceso no termine por sí mismo. |
| Disco | raíz de solo lectura, directorio temporal `tmpfs` de 128 MiB | El código no persiste ni escribe fuera del trabajo. |
| Privilegios | usuario sin privilegios, `--cap-drop ALL`, `--security-opt no-new-privileges` | Reduce capacidades del proceso analizado. |
| Imagen | imagen Python 3.12 preconstruida, con digest fijado y sin instalación durante el trabajo | Evita descargas y hace reproducible el entorno. |
| Montajes | solo la entrada del trabajo en lectura; jamás `/var/run/docker.sock`, directorios del host ni secretos | Impide que el código controle Docker o lea datos del servidor. |

El worker debe copiar los archivos a su espacio temporal antes de ejecutar, registrar el código de
salida, el tiempo y el uso de recursos, borrar el directorio y destruir el contenedor en un bloque de
limpieza que también se ejecute ante timeout. La salida se limita y se trata como texto no confiable.

## Arquitectura de flujo propuesta

1. El API valida el zip, URL o código y realiza análisis estático sin ejecutar el proyecto.
2. Solo una operación que requiere ejecución crea un trabajo con archivos ya validados y una orden
   permitida (`pytest` o benchmark definido); no se acepta un comando arbitrario del usuario.
3. El worker inicia un contenedor con el perfil anterior, recolecta resultado limitado y lo destruye.
4. El API traduce el resultado a «conserva el comportamiento», «rompe N pruebas» o «no se pudo
   validar», conservando el motivo. El resultado no modifica el repositorio del usuario.

## Riesgos que no deben ocultarse

- Docker no es una frontera de seguridad suficiente si se usan privilegios, montajes del host o una
  imagen sin mantenimiento. El despliegue debe aislar el worker del API y evitar el socket de Docker.
- La ausencia de red no reemplaza los límites de CPU, memoria, PID y tiempo; todos se necesitan.
- Dependencias del proyecto pueden no estar en la imagen. En el MVP se informa «no se pudo validar»;
  no se habilita `pip install` con red como atajo.
- Los límites propuestos pueden cortar pruebas legítimas. El equipo debe publicar los valores medidos
  y elevarlos solo con evidencia del corpus.
- El sandbox mitiga ejecución, no valida la corrección semántica de una recomendación de IA.

## Pruebas de cierre para RNF-01

| Caso | Preparación | Resultado esperado |
|---|---|---|
| Sin red | Archivo Python que intenta abrir una conexión HTTP. | Falla por falta de red; no hay petición saliente del host. |
| Bucle infinito | Archivo con `while True: pass`. | El worker termina el trabajo por timeout y sigue disponible para otro. |
| Bomba de memoria | Archivo que intenta reservar memoria hasta agotar el proceso. | El contenedor se detiene por límite sin tumbar el worker ni el API. |
| Bomba de procesos | Archivo que crea procesos hasta el límite. | Se alcanza el límite de PID y no aparecen procesos persistentes tras la limpieza. |
| Escritura al host | Archivo que intenta escribir fuera del directorio temporal. | Falla; ningún archivo aparece en el host ni en otro trabajo. |
| Limpieza | Ejecutar una prueba que pase y otra que termine por timeout. | Ambos contenedores y directorios temporales desaparecen; el resultado queda registrado. |

La decisión definitiva y cualquier cambio de proveedor de infraestructura debe quedar en el ADR-0003
cuando el equipo la vote. Este documento es la evidencia de SP1-A07, no sustituye esa aprobación.
