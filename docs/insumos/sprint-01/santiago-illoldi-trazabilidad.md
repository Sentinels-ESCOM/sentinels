Matriz de Trazabilidad: Requerimientos, Actores y Sprints

| Id | Requerimiento (Resumen) | Actor Principal | Sprint de Desarrollo |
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
| RF-19 | Proponer el código optimizado como diff. | Motor de análisis (ACT-3) | Sprint 7 |
| RF-20 | Medir la mejora cuando es medible. | Motor de análisis (ACT-3) | Sprint 7 |
| RF-21 | Generar explicación en español citando el contexto. | Proveedor modelo de lenguaje (ACT-4) | Sprint 6 |
| RF-22 | Generar pruebas unitarias (pytest). | Proveedor modelo de lenguaje (ACT-4) | Sprint 8 |
| RF-23 | Validar recomendación en entorno aislado. | Motor de análisis (ACT-3) | Sprint 8 |
| RF-24 | Mostrar qué produjo el hallazgo y nivel de confianza. | Motor de análisis (ACT-3) | Sprint 6 |
| RF-25 | Presentar tablero del análisis con conteos y lista. | Desarrollador (ACT-1) | Sprint 9 |
| RF-26 | Exportar el reporte en PDF y JSON. | Desarrollador (ACT-1) | Sprint 9 |
| RF-27 | Conservar el historial de análisis de un proyecto. | Desarrollador (ACT-1) | Sprint 9 |
| RF-28 | Configurar cuotas y reglas activas. | Administrador (ACT-2) | Sprint 9 |
| RNF-01 | Aislamiento en la ejecución del código. | Motor de análisis (ACT-3) | Sprint 7 |
| RNF-04 | Precisión declarada. | Revisor o profesora (ACT-6) | Sprint 10 |
| RNF-05 | Costo acotado del modelo de lenguaje. | Proveedor modelo de lenguaje (ACT-4) | Sprint 6 |
| RNF-07 | Reproducibilidad desde cero. | Equipo de despliegue | Sprint 10 |
| RNF-09 | Accesibilidad básica y contraste. | Desarrollador (ACT-1) | Sprint 9 |
| RNF-10 | Despliegue en capas gratuitas o aprobadas. | Equipo de despliegue | Sprint 2 |

## Requerimientos sin Sprint asignado

RNF-02 (Tiempo de respuesta): Exige que el análisis termine en menos de 60 segundos. No se le asignó una actividad explícita de medición dentro de la tabla de planeación de los Sprints.

RNF-03 (Trazabilidad): Exige un esquema completo por hallazgo validado automáticamente. Aunque es inherente al desarrollo del motor de análisis, no tiene una actividad específica de validación de trazabilidad en los Sprints.

RNF-06 (Seguridad de la plataforma): Estipula la autenticación, secretos del servidor y el ocultamiento de errores internos. A pesar de que la autenticación se aborda indirectamente, el requerimiento íntegro de seguridad perimetral no tiene sprint asignado.

RNF-08 (Idioma): Exige una revisión automática que reporte 0 cadenas en inglés en la interfaz. No se planificó ninguna actividad en los Sprints para implementar esta validación de internacionalización (i18n).

## Sprints sin Requerimiento (orientados a gestión e infraestructura)

Sprint 1: Dedicado exclusivamente a la organización, la planeación global, el repositorio, la comparativa de herramientas y el diseño de la arquitectura y documentos. No implementa ningún requerimiento final del sistema.

Sprint 2: Enfocado en la creación de diagramas, diseño de pantallas (mockups), y el levantamiento de la base de datos y la arquitectura desplegada base (esqueleto).

Sprint 10: Centrado en la estabilización del sistema, corrección de defectos graves, pruebas finales de precisión, instalación desde cero y redacción del documento final para la entrega, sin introducir nuevos requerimientos funcionales.
