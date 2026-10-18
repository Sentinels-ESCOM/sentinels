# Estudio de validación · Sentinels

- **Proyecto:** Sentinels · Analizador de código Python asistido por IA · Ingeniería de Software para Sistemas Inteligentes · ESCOM-IPN · 6BM2
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Fecha:** 16 de octubre de 2026 (Sprint 4 de 10)
- **Archivo:** `docs/insumos/sprint-04/santiago-illoldi-estudio-validacion.md`
- **Fuentes internas:** documento del Sprint 2 (secciones 3 y 4), ADR-0001, ADR-0005, guías de tareas de los Sprints 3 y 4, pruebas de aceptación de los Sprints 3 y 4 (`santiago-illoldi-aceptacion-s3.md`, `santiago-illoldi-ejecucion-s3.md`, `santiago-illoldi-aceptacion-s4.md`).

## Resumen

La **validación** responde a «¿estamos construyendo el producto correcto?»: si lo que se construye satisface las necesidades de quien lo pidió y de quien lo usará. Es distinta de la **verificación** («¿lo estamos construyendo bien?»), que comprueba que el código cumple su especificación con pruebas automáticas.

Este estudio define cómo se valida Sentinels: qué necesidades tiene cada parte interesada, qué requerimientos las atienden, con qué método y con qué umbral se acepta cada una, qué evidencia hay al 16 de octubre y qué falta por sprint. A la fecha, **los requerimientos están validados con la profesora** (lista cerrada de reglas ratificada el 29 de septiembre) y **la IA tiene una primera medición** (Sprint 2), pero **el producto todavía no se ha validado en uso**: en las pruebas de aceptación del Sprint 3 sobre la web desplegada pasaron 0 de 17 escenarios, por falta de integración y no por defectos de lo programado.

---

## 1 · Objetivo y alcance

**Objetivo.** Establecer un plan para comprobar, con evidencia que se pueda mostrar en clase, que Sentinels resuelve las necesidades de la profesora (cliente del proyecto) y de los estudiantes y desarrolladores (usuarios), y registrar el resultado de esa comprobación sprint a sprint.

**Alcance.** El sistema descrito en la sección 3.2 del documento del Sprint 2: carga de código, análisis en tres ejes, explicación con IA, validación de recomendaciones en entorno aislado, tablero y reporte. Las pruebas unitarias del código (pytest, CI) quedan fuera: son verificación y las lleva cada autor.

---

## 2 · Partes interesadas y sus necesidades

| Id | Parte interesada | Necesidad | De dónde sale |
|---|---|---|---|
| N-01 | Profesora (cliente) | Un analizador acotado a un solo lenguaje, para no «vender otras variables» | Enunciado de la maestra §2 (ADR-0001) |
| N-02 | Profesora | Un sistema «100 % IA», que use el modelo de lenguaje y agentes | Enunciado §1 (ADR-0001) |
| N-03 | Profesora | Saber exactamente qué buenas prácticas y qué seguridad se validan | Revisión del 29-sep (lista cerrada RF-07 a RF-18) |
| N-04 | Profesora | Ver cada avance funcionando («a ver, muéstralo») y con porcentajes reales | Revisiones de los martes; «prefiero ver un 0 % … que un 100 % que no es real» |
| N-05 | Estudiante o desarrollador | Una primera revisión de su código Python sin instalar nada | Documento del Sprint 2, sección 3.2 |
| N-06 | Estudiante o desarrollador | Entender cada problema: dónde está, por qué importa y cómo corregirlo, en español | RF-21, RNF-08 |
| N-07 | Estudiante o desarrollador | Poder confiar en el resultado: distinguir lo que detectó una regla de lo que dijo la IA | Sección 3.1 del documento (riesgo de que el modelo invente) |
| N-08 | Estudiante o desarrollador | Que su código y sus datos no se expongan ni se usen sin permiso | RN-05, RN-09, RNF-06 |
| N-09 | Equipo y operación | Que subir código ajeno no ponga en riesgo el servidor | RNF-01, ADR-0003, ADR-0006 |
| N-10 | Equipo y operación | Operar sin costo | RNF-10, ADR-0002 |

---

## 3 · Matriz de validación

Para cada necesidad: qué requerimientos la atienden, cómo se valida, cuál es el umbral de aceptación (tomado del criterio del documento del Sprint 2 cuando existe) y en qué sprint.

| Necesidad | Requerimientos | Método de validación | Umbral de aceptación | Sprint |
|---|---|---|---|---|
| N-01 | ADR-0001, RN-01 | Prueba de aceptación con un archivo de otro lenguaje | Se lista como «no analizado» y no se analiza (AC-S4-10) | 4 |
| N-02 | RF-21, RF-32, RF-34 | Conjunto de evaluación de IA escrito a mano antes de consultar al modelo | RF-32: ≥ 8 de 10 elementos recuperados y ≤ 2 de 10 inventados; RF-21: ≥ 19 de 20 respuestas cumplen el esquema | 3–6 |
| N-03 | RF-07 a RF-18, RN-06 | Revisión con la profesora; corpus etiquetado; prueba de aceptación de reglas evaluadas | Lista ratificada; ≥ 90 % de detección y 0 falsos positivos en el archivo limpio; el reporte declara las reglas evaluadas (AC-S4-09) | 1–2 (lista), 4–7 (detección) |
| N-04 | Todos | Pruebas de aceptación en la web desplegada, desde una computadora ajena al autor, cada lunes | «X de Y pasan», con captura de cada escenario | Cada sprint desde el 3 |
| N-05 | RF-01 a RF-06, RF-25 | Pruebas de aceptación; prueba con usuarios (sección 5) | AC-S3 y AC-S4 pasan; ≥ 4 de 5 usuarios completan la tarea sin ayuda | 3–4; 9 |
| N-06 | RF-21, RNF-08 | Revisión de explicaciones con rúbrica; revisión de idioma | Explicación ≤ 120 palabras que cita archivo, línea y regla; 0 cadenas en inglés | 4; 9 |
| N-07 | RF-24, RNF-03, RNF-04, RNF-17, RN-03 | Prueba de aceptación del instrumento y estado; tabla de precisión publicada | 0 hallazgos sin instrumento; todo resultado de IA marcado [IA] con modelo y versión; nada «validada» sin prueba en el entorno aislado (AC-S4-07) | 4; 10 |
| N-08 | RN-05, RN-09, RN-10, RNF-06 | Prueba con dos cuentas; prueba sin aceptación | B no ve lo de A (AC-S3-01); sin aceptación, 0 llamadas al proveedor (AC-S3-17) | 3–5 |
| N-09 | RNF-01, ADR-0006 | Zips hostiles; pruebas de cierre del entorno aislado | 7 de 7 zips hostiles rechazados con su motivo (AC-S3-10 a 16); 6 de 6 pruebas de cierre de RNF-01 | 3; 7 |
| N-10 | RNF-10, RNF-05 | Revisión de cuentas y facturación de cada servicio | $0 y ninguna tarjeta registrada | Cada sprint |

---

## 4 · Métodos de validación

### 4.1 Revisión con la profesora (validación de requerimientos)

La profesora es el cliente: cada martes revisa el avance y sus indicaciones se registran y se convierten en cambios del sprint siguiente. Es el método que valida **qué** se construye.

| Fecha | Qué validó o pidió | Cómo se atendió |
|---|---|---|
| 29-sep | Ratificó la lista cerrada RF-07 a RF-18, incluida la detección de secretos por entropía (RF-15) y las pruebas generadas con IA (RF-22); pidió especificar mejor la capa de IA | Se precisaron RF-19, RF-21 a RF-24 y se agregaron RF-32 a RF-34, RNF-16, RNF-17, RN-09 y RN-10 |
| 6-oct | Detalle de casos de uso por cada integrante, diagrama en notación UML, sin rol propio de la profesora, anexos aparte, cifras iguales en clase y documento | Fichas v2 de 9 casos de uso, diagrama UML, se retiraron ACT-6 y CU-11 (guía del Sprint 3, sección 1) |
| 14-oct | Revisión del Sprint 3: se presentaron los avances, el documento del sprint y el resultado de las pruebas de aceptación en la web desplegada (0 de 17). [Completar: indicaciones de la profesora, citadas textualmente.] | [Completar: cambios que generó; por ejemplo, la versión 2 de la guía del Sprint 4 si se publicó, y las correcciones del diagrama UML pedidas ese día (SP4-A26.2).] |

### 4.2 Pruebas de aceptación sobre la web desplegada

Escenarios escritos desde fuera del código (qué se abre, qué se hace, qué se ve), con el criterio del documento citado textualmente, y ejecutados en la web de Vercel desde una computadora que no es la del autor, como lo haría la profesora. Se usan archivos de prueba propios del equipo de documentación, independientes del corpus con el que se calibra el motor.

### 4.3 Conjunto de evaluación de la IA

Las respuestas esperadas se escriben a mano y se registran en el repositorio **antes** de consultar al modelo (regla R5 de la guía del Sprint 3), para que la respuesta del modelo no contamine lo esperado. Se mide con temperatura 0, dos corridas, y se reporta el número real aunque no alcance el umbral (sección «Cómo se mide» del documento del Sprint 2).

### 4.4 Corpus etiquetado del motor

Archivos con defectos sembrados y un archivo limpio, con etiquetas escritas a mano antes de la primera corrida del motor (SP4-A02). Mide detección y falsos positivos por regla (RNF-04).

### 4.5 Prueba con usuarios (propuesta)

Ninguno de los métodos anteriores pone el sistema frente a sus usuarios reales. Se propone, para el Sprint 9, una prueba con 5 estudiantes de la ESCOM ajenos al equipo:

- **Tarea:** crear un proyecto, subir un zip de un trabajo propio (o uno de ejemplo), analizarlo y explicar con sus palabras dos hallazgos del tablero.
- **Mediciones:** tarea completada sin ayuda (sí/no), tiempo, y un cuestionario SUS (System Usability Scale) de 10 preguntas.
- **Umbral propuesto:** ≥ 4 de 5 completan la tarea sin ayuda y SUS promedio ≥ 68 (valor que suele tomarse como usabilidad aceptable).
- **Cuidado:** cada participante acepta por escrito; se usa el código de ejemplo si el participante no quiere subir el suyo; no se registran nombres ni boletas.

---

## 5 · Resultados a la fecha (16 de octubre)

| Método | Resultado | Evidencia |
|---|---|---|
| Revisión con la profesora | Requerimientos de análisis ratificados (29-sep); indicaciones del 6-oct atendidas en el Sprint 3; revisión del Sprint 3 el 14-oct [completar con su resultado] | Documento del Sprint 2, sección 4.1; guía del Sprint 3 |
| Pruebas de aceptación del Sprint 3 | **0 de 17 pasan**: 2 fallan (inicio de sesión que lleva a una página inexistente y registro de una segunda cuenta; recuperación de contraseña) y 15 no se pudieron ejecutar porque las pantallas de proyectos y de contexto no estaban integradas | `santiago-illoldi-ejecucion-s3.md` |
| Validación de entrada | Los 8 zips de prueba se comportan como se espera fuera de la web (7 rechazados con su motivo, 1 aceptado); falta comprobarlo desde la web | `santiago-illoldi-aceptacion-s3.md` |
| Conjunto de evaluación de IA (Sprint 2) | Gemini 3.5 Flash-Lite: 10 de 10 respuestas con formato e identidad válidos en 5 hallazgos × 2 corridas | ADR-0005 |
| Pruebas de aceptación del motor (Sprint 4) | Escritas (10 escenarios); se ejecutan el 19-oct | `santiago-illoldi-aceptacion-s4.md` |

**Lectura.** Lo que la profesora pidió está bien entendido y especificado (validación de requerimientos), y las piezas probadas aisladas se comportan como deben. Lo que todavía no está validado es el **producto en uso**: el Sprint 3 mostró que un usuario no podía recorrer el flujo en la web desplegada. Las causas fueron de integración y de configuración del correo, y ambas son arrastres del Sprint 4 (SP4-A12 y SP4-A14).

---

## 6 · Plan de validación por sprint

| Sprint | Qué se valida | Método | Responsable |
|---|---|---|---|
| 4 (19-oct) | Motor RF-07 a RF-12, instrumento (RF-24), tablero (RF-25), RN-01, RN-06; repetir cuentas (AC-S3-01, AC-S3-08) | Aceptación en web (SP4-A29, SP4-A30); corpus v1 (SP4-A01.4) | Francisco · Sergio · Mariana |
| 5 | Seguridad básica (RF-13 a RF-17), enmascarado (RN-10), resistencia a instrucciones (RNF-16) | Aceptación en web; corpus de seguridad; conjunto de IA v1.5 | Análisis y documentación · Núcleo |
| 6 | Resumen del diagnóstico (RF-34); comparación de modelos (RNF-17) | Conjunto de IA v2 | Análisis y documentación · Núcleo |
| 7 | Entorno aislado (RNF-01) y optimización (RF-18 a RF-20) | 6 pruebas de cierre del entorno aislado; aceptación en web | Núcleo · Análisis y documentación |
| 8 | Validación de recomendaciones (RF-23) | Una recomendación correcta y una saboteada (SP8-A04) | Análisis y documentación |
| 9 | Flujo completo, idioma, accesibilidad, navegadores (RNF-08, RNF-09, RNF-15) | Prueba con 5 usuarios (sección 4.5); Lighthouse ≥ 90 | Análisis y documentación |
| 10 | Producto completo | Aceptación de todos los escenarios acumulados; tabla de precisión (RNF-04) | Todos |

Cada lunes se reporta «X de Y pasan» y se dice igual en la presentación del martes.

---

## 7 · Amenazas a la validez y cómo se reducen

| Amenaza | Por qué importa | Cómo se reduce |
|---|---|---|
| El mismo equipo escribe el corpus y el motor | El motor podría ajustarse a los casos conocidos | Etiquetas con commit anterior a la primera corrida; las pruebas de aceptación usan un proyecto propio, distinto del corpus (Sprint 4) |
| La respuesta del modelo contamina lo esperado | Mediciones de IA infladas | Respuestas esperadas escritas antes de consultar (regla R5) |
| Un solo cliente (la profesora) | Las necesidades de los estudiantes se suponen | Prueba con usuarios en el Sprint 9 |
| Muestras pequeñas (3 contextos, 20 hallazgos, 5 usuarios) | Los porcentajes tienen mucha variación | Se reportan los números absolutos junto con el porcentaje |
| Quien prueba conoce el sistema | Puede «saber» cómo esquivar un defecto | Ejecución desde una computadora ajena al autor y siguiendo pasos escritos, no de memoria |
| El modelo cambia de versión | Una medición deja de valer | Cada métrica de IA registra modelo y versión (RNF-17) |

---

## 8 · Estudio de viabilidad

El estudio de viabilidad responde tres preguntas antes de comprometer el esfuerzo del equipo. El detalle de costos, riesgos y calendario está en el estudio de factibilidad (`santiago-illoldi-estudio-factibilidad.md`); aquí se resume la respuesta a cada pregunta.

| Pregunta | Respuesta | Dictamen |
|---|---|---|
| ¿El sistema contribuye a los objetivos? | Sí. Cumple el objetivo general del proyecto (documento del Sprint 2, sección 3.3) y lo que pidió la profesora: un solo lenguaje, uso de IA y agentes, y una lista cerrada de reglas ratificada el 29-sep. Para los usuarios, ofrece una primera revisión de su código sin instalar nada. | Viable |
| ¿Se puede hacer con la tecnología y el presupuesto actuales? | Sí, con una condición. Todo usa herramientas gratuitas y maduras, y el costo es de $0 en capas gratuitas sin tarjeta. La condición es el host del entorno aislado, que debe resolverse antes del Sprint 6. | Viable con condición |
| ¿Se integra con lo que ya existe? | Sí. Recibe el código como el usuario ya lo tiene (zip, repositorio público de GitHub o pegado), usa los estándares que el usuario ya conoce (PEP 8, ruff, pytest) y nunca modifica su proyecto. Por dentro, la web y la API se comunican por un contrato OpenAPI. | Viable |

### 8.1 ¿Contribuye a los objetivos?

- **Objetivo del proyecto.** «Desarrollar una aplicación web asistida por inteligencia artificial que reciba proyectos en Python y proporcione un diagnóstico validado en los ejes de buenas prácticas, seguridad básica y optimización, garantizando la ejecución segura del código analizado mediante un entorno aislado» (documento del Sprint 2, sección 3.3). Cada eje tiene sus requerimientos (RF-07 a RF-12, RF-13 a RF-17 y RF-18 a RF-20), y la validación de las propuestas tiene RF-23.
- **Objetivo de la materia.** La profesora pidió un sistema «100 % IA» que pudiera usar agentes y que se acotara a un lenguaje (ADR-0001). El sistema usa el modelo para explicar hallazgos (RF-21), procesar el contexto del proyecto (RF-32) y resumir el diagnóstico con un agente (RF-34), sobre un solo lenguaje: Python.
- **Objetivo de los usuarios.** Estudiantes y desarrolladores obtienen una revisión en español, con cada hallazgo ligado a su archivo, línea, regla e instrumento (RF-24), y con lo que aportó la IA marcado aparte como [IA].

### 8.2 ¿Se puede con la tecnología y el presupuesto actuales?

- **Tecnología.** Next.js, FastAPI, Supabase, ruff y el parser `ast` de Python son gratuitos y ya están en uso. El análisis estático no ejecuta código, así que no depende del entorno aislado. El modelo de lenguaje está detrás de una capa que permite cambiar de proveedor y usar uno simulado en las pruebas (ADR-0005).
- **Presupuesto.** $0: Vercel, Render, Supabase y la API de Gemini en sus capas gratuitas, sin tarjeta (ADR-0002, ADR-0005). Si se rebasaran los límites, el costo máximo sería de 52 USD al mes, que no está previsto ni aprobado.
- **Condición.** Ninguno de los servicios actuales permite levantar contenedores para el entorno aislado (ADR-0003). Si no se consigue un host antes del Sprint 6, RF-20, RF-22 y RF-23 se recortan y las recomendaciones se muestran «sin validar» (RN-03). El resto del sistema sigue siendo viable.

### 8.3 ¿Se integra con lo que ya existe?

- **Con el trabajo del usuario.** Acepta el código en los formatos en que ya lo tiene: zip (RF-03), repositorio público de GitHub (RF-04) o código pegado (RF-05), y el contexto en texto, `.md` o `.txt` (RF-06). No pide instalar nada ni cambiar su proyecto: nunca lo modifica por su cuenta. El reporte se exporta en PDF y JSON (RF-26, Sprint 9) para usarlo fuera del sistema.
- **Con herramientas y estándares conocidos.** Revisa contra PEP 8 y PEP 257, usa ruff como instrumento y pytest para validar propuestas; los resultados hablan el mismo idioma que las herramientas que el usuario ya usa.
- **Con servicios externos.** Se conecta a GitHub solo para leer repositorios públicos, a Supabase para cuentas y datos, y al proveedor del modelo solo con la aceptación del usuario (RN-09). Si GitHub o el proveedor no responden, el sistema sigue funcionando (RNF-12).
- **Entre sus propias partes.** La web y la API se comunican por un contrato OpenAPI (v0.3 en el Sprint 4) y todo vive en un solo repositorio. El Sprint 3 mostró que el riesgo de integración está dentro del equipo (piezas terminadas que no llegan a la web desplegada), no en los sistemas externos; por eso las pruebas de aceptación se corren cada semana sobre lo desplegado.

**Dictamen.** El proyecto es **viable**: contribuye a los objetivos, se puede construir con la tecnología y el presupuesto actuales, y se integra con lo que el usuario y el equipo ya usan. La única condición abierta es el host del entorno aislado.

## 9 · Conclusión

Sentinels tiene **validados sus requerimientos**: lo que se construye es lo que la profesora pidió y ratificó, con criterios de aceptación medibles para cada requerimiento. **Falta validar el producto en uso**, y el plan de la sección 6 lo hace sprint a sprint con pruebas de aceptación sobre la web desplegada, el conjunto de evaluación de la IA y, en el Sprint 9, una prueba con usuarios reales. El indicador que mejor resume el estado es el resultado semanal de las pruebas de aceptación: en el Sprint 3 fue 0 de 17 por integración; la meta es que cada sprint suba sin que cambien los criterios.
