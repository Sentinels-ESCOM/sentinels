| **Id** | **Requerimiento (Resumen)** | **Actor Principal** | **Sprint de Desarrollo** |
| --- | --- | --- | --- |
| RF-01 | Registrarse e iniciar sesión con correo y contraseña. | Desarrollador (ACT-1) | Sprint 3 |
| RF-02 | Crear un proyecto dando nombre y descripción. | Desarrollador (ACT-1) | Sprint 3 |
| RF-03 | Cargar el código de un proyecto en un archivo zip. | Desarrollador (ACT-1) | Sprint 3 |
| RF-04 | Cargar el código dando la URL de un repositorio público. | Desarrollador (ACT-1) / GitHub (ACT-5) | Sprint 3 |
| RF-05 | Pegar un archivo Python directamente. | Desarrollador (ACT-1) | Sprint 3 |
| RF-06 | Adjuntar contexto en lenguaje natural. | Desarrollador (ACT-1) | Sprint 3 |
| RF-07 | Detectar nombres que no siguen PEP 8. | Motor de análisis (ACT-3) | Sprint 4 |
| RF-08 | Detectar funciones, clases y módulos sin docstring. | Motor de análisis (ACT-3) | Sprint 4 |
| RF-09 | Detectar problemas de formato. | Motor de análisis (ACT-3) | Sprint 4 |
| RF-10 | Detectar complejidad excesiva. | Motor de análisis (ACT-3) | Sprint 4 |
| RF-11 | Detectar código muerto y duplicado. | Motor de análisis (ACT-3) | Sprint 4 |
| RF-12 | Detectar manejo de errores deficiente. | Motor de análisis (ACT-3) | Sprint 4 |
| RF-13 | Detectar inyección de código. | Motor de análisis (ACT-3) | Sprint 5 |
| RF-14 | Detectar inyección SQL. | Motor de análisis (ACT-3) | Sprint 5 |
| RF-15 | Detectar secretos escritos en el código. | Motor de análisis (ACT-3) | Sprint 5 |
| RF-16 | Detectar deserialización y funciones inseguras. | Motor de análisis (ACT-3) | Sprint 5 |
| RF-17 | Detectar dependencias con vulnerabilidades conocidas. | Motor de análisis (ACT-3) | Sprint 5 |
| RF-18 | Detectar patrones ineficientes. | Motor de análisis (ACT-3) | Sprint 7 |
| RF-19 | Proponer una propuesta de código optimizado como diff. | Motor de análisis (ACT-3) | Sprint 7 |
| RF-20 | Medir la mejora cuando es medible. | Motor de análisis (ACT-3) | Sprint 7 |
| RF-21 | Generar explicación en español del hallazgo citando contexto. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 4 |
| RF-22 | Generar pruebas unitarias en pytest. | Motor de análisis (ACT-3) / Proveedor (ACT-4) | Sprint 7 |
| RF-23 | Validar recomendación en entorno aislado. | Motor de análisis (ACT-3) | Sprint 8 |
| RF-24 | Mostrar estado de validación e instrumento productor. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 4 |
| RF-25 | Presentar tablero del análisis con conteo por eje y severidad. | Desarrollador (ACT-1) | Sprint 9 |
| RF-26 | Exportar el reporte en PDF y JSON. | Desarrollador (ACT-1) | Sprint 9 |
| RF-27 | Conservar el historial de análisis de un proyecto. | Desarrollador (ACT-1) | Sprint 9 |
| RF-28 | Configurar cuotas y reglas activas. | Administrador (ACT-2) | Sprint 9 |
| RF-29 | Borrar un proyecto suyo. | Desarrollador (ACT-1) | Sprint 3 |
| RF-30 | Recuperar contraseña por correo. | Desarrollador (ACT-1) | Sprint 3 |
| RF-31 | Bloquear o eliminar cuentas de usuario. | Administrador (ACT-2) | Sprint 9 |
| RF-32 | Procesar el contexto en lenguaje natural con modelo. | Proveedor del modelo de lenguaje (ACT-4) | Propuesta (Sprint 3) |
| RF-33 | Propuesta de corrección como diff para funciones. | Proveedor del modelo de lenguaje (ACT-4) | Propuesta (Sprint 5) |
| RF-34 | Resumir el diagnóstico en español y priorizar. | Proveedor del modelo de lenguaje (ACT-4) | Propuesta (Sprint 6) |
| RNF-01 | Aislamiento en la ejecución del código. | Motor de análisis (ACT-3) | Sprint 7 |
| RNF-02 | Tiempo de respuesta de menos de 60 segundos. | Motor de análisis (ACT-3) | Sprint 4 |
| RNF-03 | Trazabilidad del hallazgo. | Motor de análisis (ACT-3) | Sprint 4 |
| RNF-04 | Precisión declarada en el corpus propio. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-05 | Costo acotado del consumo del modelo. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 2 |
| RNF-06 | Seguridad de la plataforma. | Desarrollador / GitHub (ACT-1, ACT-5) | Sprint 3 |
| RNF-07 | Reproducibilidad del sistema. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-08 | Interfaz, mensajes y reportes en español. | Desarrollador / Administrador (ACT-1, ACT-2) | Sprint 9 |
| RNF-09 | Accesibilidad básica. | Desarrollador / Administrador (ACT-1, ACT-2) | Sprint 9 |
| RNF-10 | Despliegue en capas gratuitas o aprobadas. | Administrador (ACT-2) | Sprint 2 |
| RNF-11 | Concurrencia de varios análisis a la vez. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-12 | Tolerancia a fallas externas. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 2 |
| RNF-13 | Cifrado en tránsito y en reposo (HTTPS). | Administrador (ACT-2) | Sprint 2 |
| RNF-14 | Recuperación después de una falla. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-15 | Compatibilidad con navegadores recientes. | Desarrollador / Administrador (ACT-1, ACT-2) | Sprint 9 |
| RNF-16 | Resistencia a instrucciones incrustadas. | Proveedor del modelo de lenguaje (ACT-4) | Propuesta (Sprint 5) |
| RNF-17 | Precisión de la IA declarada. | Motor de análisis (ACT-3) / Administrador (ACT-2) | Propuesta (Sprint 4, 6, 8, 10) |
| RN-01 | Analizar solo proyectos en Python. | Motor de análisis (ACT-3) | Sprint 3 |
| RN-02 | Severidad única por hallazgo. | Motor de análisis (ACT-3) | Sprint 4 |
| RN-03 | Mostrar recomendación validada si pasan pruebas en sandbox. | Motor de análisis (ACT-3) | Sprint 8 |
| RN-04 | Cada análisis consume cuota diaria. | Motor de análisis (ACT-3) | Sprint 3 |
| RN-05 | Proyecto pertenece a un solo usuario. | Desarrollador (ACT-1) | Sprint 2 |
| RN-06 | Reporte declara la lista de reglas evaluadas. | Motor de análisis (ACT-3) | Sprint 9 |
| RN-07 | Al borrar proyecto se borra código y reportes. | Desarrollador (ACT-1) | Sprint 3 |
| RN-08 | Contexto en lenguaje natural es opcional. | Desarrollador (ACT-1) | Sprint 3 |
| RN-09 | Código se envía a IA solo si usuario acepta. | Desarrollador (ACT-1) | Propuesta (Sprint 3) |
| RN-10 | Enmascarado de secretos antes de enviar a IA. | Motor de análisis (ACT-3) | Propuesta (Sprint 5) |

## Requerimientos de IA y su sprint

### 1. RF-32 (Requerimiento Funcional 32)

- **Ámbito:** Procesar el contexto en lenguaje natural con modelo.
- **Explicación:** Se asigna al Sprint 3, específicamente en la actividad SP3-A07, la cual aborda el procesamiento del contexto en lenguaje natural utilizando el modelo.

### 2. RF-33 (Requerimiento Funcional 33)

- **Ámbito:** Propuesta de corrección como diff para funciones.
- **Explicación:** Se asigna principalmente al Sprint 5, en la actividad SP5-A06, donde se generarán propuestas de corrección como diff para los hallazgos de buenas prácticas y seguridad. Además, cuenta con actividades de medición en la actividad SP8-A06 del Sprint 8.

### 3. RF-34 (Requerimiento Funcional 34)

- **Ámbito:** Resumir el diagnóstico en español y priorizar.
- **Explicación:** Se asigna al Sprint 6, dentro de la actividad SP6-A06, enfocada en la creación del resumen y priorización del diagnóstico por parte de un agente de IA con herramientas de solo lectura.

### 4. RNF-16 (Requerimiento No Funcional 16)

- **Ámbito:** Resistencia a instrucciones incrustadas.
- **Explicación:** Se asigna al Sprint 5, en la actividad SP5-A07, que implementa la resistencia a instrucciones incrustadas en el código.

### 5. RNF-17 (Requerimiento No Funcional 17)

- **Ámbito:** Precisión de la IA declarada.
- **Explicación:** Su implementación inicial ocurre en el Sprint 4 con la actividad SP4-A10 para generar la primera tabla de métricas. Al ser un requerimiento de medición continua, mantiene actividades asignadas en los sprints 6, 8, 9 y 10 (SP6-A10, SP8-A05, SP9-A06, SP10-A07).

### 6. RN-09 (Regla de Negocio 09)

- **Ámbito:** Código se envía a IA solo si usuario acepta.
- **Explicación:** Se asigna al Sprint 3, abarcado por las actividades SP3-A08 (bloqueo de consulta sin aceptación) y SP3-A09 (pantalla de revisión y aceptación de envío al proveedor).

### 7. RN-10 (Regla de Negocio 10)

- **Ámbito:** Enmascarado de secretos antes de enviar a IA.
- **Explicación:** Se asigna al Sprint 5, en la actividad SP5-A07, que asegura el enmascarado de los secretos antes de realizar cualquier consulta al modelo.

## Sprints sin Requerimiento (orientados a gestión e infraestructura)

- **Sprint 1:** Dedicado exclusivamente a la organización, la planeación global, el repositorio, la comparativa de herramientas y el diseño de la arquitectura y documentos. No implementa ningún requerimiento final del sistema.
- **Sprint 10:** Centrado en la estabilización del sistema, corrección de defectos graves, pruebas finales de precisión, instalación desde cero y redacción del documento final para la entrega, sin introducir nuevos requerimientos funcionales.
