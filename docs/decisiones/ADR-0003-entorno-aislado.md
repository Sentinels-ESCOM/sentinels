# ADR-0003 — Entorno aislado de ejecución: worker separado con Docker endurecido

- **Estado:** propuesta
- **Fecha:** 2026-10-03 · **Decide:** Sergio Alejandro Vera Martínez (redacta, SP2-A03) · **Consultado:** Mauricio Santiago de Luis (investigación, SP1-A07), subequipo Núcleo · **Informado:** Luis Fernando Martínez González

## Contexto y problema

Sentinels recibe código Python de terceros. El análisis estático puede leerlo sin ejecutarlo, pero
medir un tiempo (RF-20), generar pruebas (RF-22) o validar una recomendación (RF-23) sí requiere
correrlo. RNF-01 exige que esa ejecución nunca ocurra en el servidor del sistema, sino en un
contenedor sin red, con límites de CPU, memoria y tiempo, destruido al terminar. El reto es lograr
ese aislamiento con el tiempo y el conocimiento disponibles en un proyecto escolar de 10 sprints,
sin convertir la infraestructura en el centro del proyecto.

## Opciones consideradas

1. **Docker Engine endurecido (`runc`).** Namespaces y cgroups; `--network none`, límites de
   CPU/memoria/PID, sistema de archivos de solo lectura, usuario sin privilegios, destrucción al
   terminar. Compatible con el stack y el conocimiento esperado del equipo.
2. **Docker con runtime gVisor (`runsc`).** Mismo formato OCI de Docker, pero intercepta llamadas al
   sistema con un kernel de aplicación por sandbox; defensa extra ante una fuga de contenedor. Mayor
   complejidad de instalación y depuración.
3. **MicroVM Firecracker.** Aislamiento basado en KVM, pensado para múltiples usuarios a la vez; la
   opción más fuerte, pero exige host Linux con KVM, imágenes de kernel/rootfs y un ciclo de vida de
   microVM propio — demasiado trabajo y riesgo de operación para los diez sprints del curso.

## Decisión

Elegimos un **worker de sandbox en un host Linux separado del API, con un contenedor Docker
endurecido (`runc`) por trabajo de ejecución**, porque es consistente con el stack definido en
ADR-0001, es compatible con Python/pytest, y es la ruta más corta y viable para demostrar RNF-01
dentro del tiempo del curso. gVisor se trata como mejora posterior, no como requisito del Sprint 1 o
2: se adopta solo si el corpus de pruebas funciona bien con él y el host de despliegue lo soporta.
Firecracker queda fuera de alcance de este proyecto escolar.

## Consecuencias

- Bueno: aísla red, CPU, memoria, procesos y tiempo con un perfil de contenedor concreto y medible
  (`--network none`, `--cpus=0.50`, `--memory=512m --memory-swap=512m`, `--pids-limit=64`, watchdog
  externo de 20 s, raíz de solo lectura con `tmpfs` de 128 MiB, usuario sin privilegios, `--cap-drop
  ALL`, `--security-opt no-new-privileges`, imagen con digest fijado, sin montar el socket de Docker
  ni directorios del host). El worker es el único proceso autorizado para levantar contenedores, no
  el API ni la interfaz.
- Malo: Docker comparte kernel con el host — una configuración descuidada, una imagen sin mantener o
  montar el socket de Docker puede permitir que el código analizado escape del contenedor. Exige un
  host Linux separado del API, con límites configurados explícitamente (Docker no los impone por
  defecto).
- Neutro: mientras el worker y sus pruebas de cierre no existan, `SANDBOX_ENABLED=false` permanece
  obligatorio — cualquier solicitud de ejecutar o medir código responde "no se pudo validar"; nunca
  se simula un resultado.

## Comprobación

El perfil de contenedor de arriba se valida con las 6 pruebas de cierre de RNF-01 que ya definió Mau:
sin red (un archivo que intenta abrir una conexión HTTP falla), bucle infinito (`while True: pass` se
corta por timeout sin tumbar el worker), bomba de memoria (se detiene por el límite sin afectar al
API), bomba de procesos (se alcanza `--pids-limit` sin dejar procesos persistentes), escritura al host
(un intento de escribir fuera del directorio temporal falla) y limpieza (contenedor y directorio
temporal desaparecen tanto si la prueba pasa como si termina por timeout). `SANDBOX_ENABLED` solo pasa
a `true` cuando las 6 pruebas pasan de forma consistente.

## Evidencia

Investigación de Mauricio (SP1-A07, 2026-09-26,
docs/insumos/sprint-01/santiago-sandbox.md) comparando Docker endurecido, Docker+gVisor y
Firecracker, con fuentes técnicas de Docker, gVisor y Firecracker. Todavía no se ha corrido ninguna
de las 6 pruebas de cierre contra una implementación real; el worker se construye hasta el Sprint 7
(SP7-A03), así que esta decisión se toma sin medición propia, solo con la investigación documental.
