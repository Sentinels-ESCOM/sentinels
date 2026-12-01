# Base del guion de pruebas de aceptación de Sentinels (borrador para la sesión en línea del viernes 6-nov)

**Hecha por:** el coordinador, a petición de Luis Fernando Martínez González (5-nov). **La continúa:** Francisco Javier
Santiago Illoldi (SP7-A25), con los escenarios ya escritos en los sprints 5 y 6 (`santiago-illoldi-aceptacion-s6.md`).
**Fuente:** lo que pidió la profesora en clase (`requerimientos/enunciado-de-la-maestra.md` §12.3) y su ejemplo de control
escolar. Es un **borrador**: se revisa antes de completarlo; se **ejecuta** con la versión final, en el Sprint 11.

## 1 · Qué mide

La **funcionalidad**: que Sentinels haga lo que dicen sus casos de uso, con datos que ya sabemos qué deben producir.
Las pruebas son **controladas** y las hacemos **nosotros**, no personas de fuera. Cada prueba saca una calificación y el
proyecto saca el promedio: el porcentaje de funcionalidad correcta.

## 2 · Reglas

- **Datos de prueba fijos:** cada prueba nombra el proyecto exacto que se carga y lo que debe salir (los esperados se
  escriben **antes** de correr, a mano). Fuentes: el conjunto de validación (SP7-A23), el corpus de optimización (SP7-A24)
  y los proyectos de aceptación de los sprints 5 y 6.
- **Una prueba = un caso de uso** con su trayectoria principal y sus alternativas (lo que puede salir mal).
- **Cada paso** dice qué hacer y qué debe pasar, y se marca **Sí** (pasó como se esperaba) o **No**, con observación.
- **Calificación de la prueba** = pasos en Sí ÷ pasos ejecutados × 100. **Funcionalidad del proyecto** = promedio de las pruebas.
- Un paso que no se pudo hacer por algo externo (la IA no respondió) se marca **No se pudo** y se cuenta aparte, con la hora.
- Los casos de uso tienen que estar actualizados a la versión que se prueba (la profesora lo pidió).

## 3 · Datos de prueba (documento aparte: `datos-de-prueba.md`, a llenar)

| Id | Qué es | Dónde está | Qué debe producir |
|---|---|---|---|
| D-01 | Cuenta de prueba con aceptación de IA y cuota disponible | la crea Luis en producción | — |
| D-02 | Cuenta de prueba **sin** aceptación de IA | ídem | mensaje de aceptación |
| D-03 | `.zip` con hallazgos sembrados de seguridad y buenas prácticas | conjunto de validación (SP7-A23) | sus hallazgos etiquetados |
| D-04 | `.zip` con hallazgos de optimización | corpus SP7-A24 | sus hallazgos de optimización |
| D-05 | `.zip` no válido (otro lenguaje, demasiado grande) | por definir | rechazo con su mensaje |
| D-06 | Proyecto con contexto de negocio | conjunto v2 (SP6) | reglas del contexto citadas |

## 4 · Formato de cada prueba (ejemplo lleno)

### P-03 · Cargar código (CU-03 · RF-03, RF-04, RF-05)

**Datos:** D-01, D-03, D-05. **Precondición:** sesión iniciada con D-01, proyecto vacío creado.

| # | Paso | Resultado esperado | Sí / No | Observación |
|---|---|---|---|---|
| 1 | Subir el `.zip` D-03 | El sistema lo acepta y muestra sus archivos `.py` | | |
| 2 | Pegar el contenido de un archivo de D-03 | Se crea el archivo con ese contenido | | |
| 3 | Elegir un repositorio de GitHub de la cuenta de prueba | Se descargan sus archivos `.py` | | |
| 4 | *(alternativa)* Subir D-05 | Se rechaza con un mensaje en español que dice por qué | | |
| 5 | *(alternativa)* Subir el `.zip` con la sesión vencida | Pide iniciar sesión de nuevo | | |

**Calificación:** ___ / 5 = ___ %

### P-14 · Proponer alternativas de corrección (CU-14 · RF-33, RF-35)

**Datos:** D-01, D-02, D-03 analizado. **Precondición:** un hallazgo de seguridad de D-03 abierto.

| # | Paso | Resultado esperado | Sí / No | Observación |
|---|---|---|---|---|
| 1 | Pedir la propuesta de corrección | Hasta 3 alternativas, cada una con diff y su explicación en tres partes marcada [IA] | | |
| 2 | Revisar cada alternativa | Muestra sus tres revisiones y su validación («conserva», «rompe N» o «no se pudo validar» con razón) | | |
| 3 | Buscar la recomendada | A lo más una, y solo si cumple las revisiones y conserva | | |
| 4 | *(alternativa)* Repetir con D-02 | Mensaje de aceptación con botón a la aceptación del proyecto; no se consume cuota | | |
| 5 | *(alternativa)* Con la cuota agotada | Mensaje de cuota; el tablero sigue usable | | |

**Calificación:** ___ / 5 = ___ %

## 5 · Pruebas propuestas (una por caso de uso vigente)

| Prueba | Caso de uso | Quién la escribe (propuesta) |
|---|---|---|
| P-01 | CU-01 Registrarse, iniciar sesión y recuperar contraseña | Plataforma |
| P-02 | CU-02 Gestionar proyectos | Plataforma |
| P-03 | CU-03 Cargar código (ejemplo lleno arriba) | Francisco |
| P-04 | CU-04 Adjuntar contexto | Análisis |
| P-05 | CU-05 Lanzar un análisis (incluye optimización, RF-18) | Núcleo |
| P-06 | CU-06 Consultar el tablero y el detalle | Plataforma |
| P-07 | CU-07 Exportar el reporte | Plataforma |
| P-08 | CU-08 Comparar dos análisis | Plataforma |
| P-09 | CU-09 Administrar cuotas, reglas y proveedor | Núcleo |
| P-10 | CU-10 Administrar cuentas | Plataforma |
| P-12 | CU-12 Procesar el contexto con IA | Núcleo |
| P-13 | CU-13 Explicar un hallazgo | Núcleo |
| P-14 | CU-14 Proponer alternativas (ejemplo lleno arriba) | Francisco |
| P-15 | CU-15 Generar pruebas | Núcleo |
| P-16 | CU-16 Validar una recomendación | Núcleo |
| P-17 | CU-17 Resumir y priorizar | Núcleo |

(CU-11 está retirado y no lleva prueba.)

## 6 · Dudas para la sesión del viernes con la profesora

1. ¿Una prueba por caso de uso, o puede haber varias por caso (una por escenario)?
2. ¿El promedio es simple entre pruebas o ponderado por número de pasos?
3. ¿Un paso que falla porque el proveedor de IA no respondió cuenta como «No» o se repite?
4. ¿Los datos de prueba van en un documento aparte o dentro de cada prueba?
