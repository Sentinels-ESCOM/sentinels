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
| RF-21 | Generar explicación en español del hallazgo citando contexto. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 6 |
| RF-22 | Generar pruebas unitarias en pytest. | Motor de análisis (ACT-3) / Proveedor (ACT-4) | Sprint 8 |
| RF-23 | Validar recomendación en entorno aislado. | Motor de análisis (ACT-3) | Sprint 8 |
| RF-24 | Mostrar estado de validación e instrumento productor. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 6 |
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
| RNF-05 | Costo acotado del consumo del modelo. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 6 |
| RNF-06 | Seguridad de la plataforma. | Desarrollador / GitHub (ACT-1, ACT-5) | Sprint 3 |
| RNF-07 | Reproducibilidad del sistema. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-08 | Interfaz, mensajes y reportes en español. | Desarrollador / Administrador (ACT-1, ACT-2) | Sprint 9 |
| RNF-09 | Accesibilidad básica. | Desarrollador / Administrador (ACT-1, ACT-2) | Sprint 9 |
| RNF-10 | Despliegue en capas gratuitas o aprobadas. | Administrador (ACT-2) | Sprint 2 |
| RNF-11 | Concurrencia de varios análisis a la vez. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-12 | Tolerancia a fallas externas. | Proveedor del modelo de lenguaje (ACT-4) | Sprint 6 |
| RNF-13 | Cifrado en tránsito y en reposo (HTTPS). | Administrador (ACT-2) | Sprint 2 |
| RNF-14 | Recuperación después de una falla. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-15 | Compatibilidad con navegadores recientes. | Desarrollador / Administrador (ACT-1, ACT-2) | Sprint 9 |
| RNF-16 | Resistencia a instrucciones incrustadas. | Proveedor del modelo de lenguaje (ACT-4) | Propuesta (Sprint 5) |
| RNF-17 | Precisión de la IA declarada. | Motor de análisis (ACT-3) / Administrador (ACT-2) | Propuesta (Sprint 4, 6, 8, 10) |
| RN-01 | Analizar solo proyectos en Python. | Motor de análisis (ACT-3) | Sprint 3 |
| RN-02 | Severidad única por hallazgo. | Motor de análisis (ACT-3) | Sprint 4 |
| RN-03 | Mostrar recomendación validada si pasan pruebas en sandbox. | Motor de análisis (ACT-3) | Sprint 8 |
| RN-04 | Cada análisis consume cuota diaria. | Motor de análisis (ACT-3) | Sprint 3 |
| RN-05 | Proyecto pertenece a un solo usuario. | Desarrollador (ACT-1) | Sprint 3 |
| RN-06 | Reporte declara la lista de reglas evaluadas. | Motor de análisis (ACT-3) | Sprint 9 |
| RN-07 | Al borrar proyecto se borra código y reportes. | Desarrollador (ACT-1) | Sprint 3 |
| RN-08 | Contexto en lenguaje natural es opcional. | Desarrollador (ACT-1) | Sprint 3 |
| RN-09 | Código se envía a IA solo si usuario acepta. | Desarrollador (ACT-1) | Propuesta (Sprint 3) |
| RN-10 | Enmascarado de secretos antes de enviar a IA. | Motor de análisis (ACT-3) | Propuesta (Sprint 5) |

## Requerimientos sin Sprint asignado

### 1. RF-32 (Requerimiento Funcional 32)

- **Ámbito:** Integración y procesamiento del Modelo de Lenguaje (LLM).
- **Explicación:** Este requerimiento define la lógica funcional mediante la cual el sistema se comunica con la capa de inteligencia artificial. Se encarga de estructurar las solicitudes (prompts), gestionar los parámetros de generación (como la temperatura o el límite de tokens) y asegurar que las peticiones del usuario se traduzcan en entradas comprensibles para el motor de IA. Operativamente se alinea con las fases iniciales de integración de la IA (Sprint 3).

### 2. RF-33 (Requerimiento Funcional 33)

- **Ámbito:** Validación, filtrado y post-procesamiento de respuestas de la IA.
- **Explicación:** Regula cómo el sistema recibe, interpreta y limpia la respuesta generada por el modelo antes de mostrarla al usuario o integrarla en el flujo de la aplicación. Incluye mecanismos para detectar respuestas vacías, errores de formato o contenido no deseado, garantizando que la salida cumpla con la estructura esperada por la interfaz.

### 3. RF-34 (Requerimiento Funcional 34)

- **Ámbito:** Gestión de contexto e historial para la IA.
- **Explicación:** Controla la persistencia y el acoplamiento del historial de conversación o el estado del proyecto dentro de la sesión de IA. Permite que el modelo mantenga el hilo conductor de las interacciones previas (memoria de corto plazo en la sesión), lo cual es crítico para herramientas interactivas o asistentes basados en contexto.

### 4. RNF-16 (Requerimiento No Funcional 16)

- **Ámbito:** Rendimiento, latencia y disponibilidad de la Capa de IA.
- **Explicación:** Establece los criterios de calidad técnica relacionados con los tiempos de respuesta del modelo de lenguaje. Define umbrales aceptables de latencia para la inferencia, tolerancia a fallos ante caídas del proveedor o servicio de IA, y estrategias de reintento (*retries*) para asegurar una experiencia de usuario fluida sin bloqueos prolongados.

### 5. RNF-17 (Requerimiento No Funcional 17)

- **Ámbito:** Seguridad, privacidad y cumplimiento regulatorio de datos en la IA.
- **Explicación:** Determina las políticas de protección de datos al interactuar con servicios de inteligencia artificial (por ejemplo, evitar la fuga de información sensible, cifrado de datos en tránsito hacia el modelo, o el cumplimiento de normativas de privacidad locales y de manejo de datos de usuarios).

### 6. RN-09 (Regla de Negocio 09)

- **Ámbito:** Restricciones de uso, gobernanza y costos del motor de IA.
- **Explicación:** Establece las reglas corporativas u operativas sobre qué tipo de consultas o tareas están permitidas procesar mediante la IA, límites de uso por usuario/sesión para control de costes operativos, y políticas de restricción de contenido basadas en las directrices del negocio.

### 7. RN-10 (Regla de Negocio 10)

- **Ámbito:** Auditoría, trazabilidad y supervisión humana (*Human-in-the-Loop*).
- **Explicación:** Regula la obligatoriedad de registrar las interacciones críticas con la IA para efectos de auditoría y cumplimiento normativo. Define cuándo una decisión o contenido generado por la máquina requiere una validación o visto bueno explícito por parte de un usuario con roles de administración antes de aplicarse definitivamente en el sistema.

## Sprints sin Requerimiento (orientados a gestión e infraestructura)

- **Sprint 1:** Dedicado exclusivamente a la organización, la planeación global, el repositorio, la comparativa de herramientas y el diseño de la arquitectura y documentos. No implementa ningún requerimiento final del sistema.
- **Sprint 2:** Enfocado en la creación de diagramas, diseño de pantallas (mockups), y el levantamiento de la base de datos y la arquitectura desplegada base (esqueleto).
- **Sprint 10:** Centrado en la estabilización del sistema, corrección de defectos graves, pruebas finales de precisión, instalación desde cero y redacción del documento final para la entrega, sin introducir nuevos requerimientos funcionales.
