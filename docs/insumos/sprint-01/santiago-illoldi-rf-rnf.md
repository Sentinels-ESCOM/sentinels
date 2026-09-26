# 2.1.1 Requerimientos funcionales

## 1. Criterios de Aceptación Medibles y Duplicados

Ausencia de duplicados: No se detectan requerimientos duplicados en las tablas. Funciones similares, como la carga de proyectos, están correctamente separadas en requerimientos distintos según su naturaleza: carga por archivo zip (RF-03), por URL de GitHub (RF-04) y por código pegado directamente (RF-05).

Alta medibilidad general: La mayoría de los criterios de aceptación están muy bien cuantificados. Los requerimientos de análisis exigen explícitamente detectar 'al menos el 90% de los casos sembrados y 0 falsos positivos'. Los RNF establecen métricas rigurosas de tiempo.

## 2. Qué Falta (Omisiones Detectadas)

Se han integrado a las tablas los requerimientos faltantes indicados en el análisis previo, tales como la eliminación de proyectos (RF-07), recuperación de contraseña (RF-08) y gestión de usuarios (RF-09). Asimismo, se clarificó el criterio de aceptación del tamaño en la carga de ZIP (RF-03).

## 3. Qué Sobra (Riesgos de Alcance)

Se plantea la sustracción del requerimiento descartado de generación de pruebas con IA para no afectar la numeración y evitar riesgos de alcance. Igualmente, se propone eliminar la cláusula de 'entropía' del requerimiento de secretos, evaluando únicamente por patrón.

## Cuenta y proyectos

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RF-01 | El usuario puede registrarse e iniciar sesión con correo y contraseña. | Registro, inicio y cierre de sesión funcionan; un usuario no ve los proyectos de otro (prueba con dos cuentas). | Alta | Propuesta |
| RF-02 | El usuario puede crear un proyecto dando nombre y descripción. | El proyecto aparece en su lista con su fecha de creación. | Alta | Propuesta |
| RF-03 | El usuario puede cargar el código de un proyecto en un archivo zip. | Un zip dentro del tamaño máximo (hasta 50 archivos o 5,000 líneas según RNF-02) se acepta y se listan sus archivos .py; un zip con rutas ../ o con binarios se rechaza con un mensaje claro. | Alta | Profesora |
| RF-04 | El usuario puede cargar el código dando la URL de un repositorio público de GitHub. | La URL de un repositorio público se descarga y se listan sus .py; una URL privada o inválida devuelve un error sin detener el sistema. | Baja | Profesora |
| RF-05 | El usuario puede pegar un archivo Python directamente. | Se crea un proyecto de un solo archivo y se puede analizar. | Alta | Propuesta |
| RF-06 | El usuario puede adjuntar contexto en lenguaje natural: reglas de negocio, requerimientos o descripción de casos de uso (texto, .md o .txt). | El contexto queda ligado al proyecto y el modelo de lenguaje lo recibe al explicar cada hallazgo. | Alta | Profesora |
| RF-29 | El usuario puede eliminar su proyecto. | Al borrar el proyecto, se eliminan permanentemente su código, reportes y metadatos asociados (cumpliendo la regla de negocio). | Alta | Propuesta |
| RF-30 | El usuario puede recuperar su contraseña. | El sistema permite solicitar un enlace de recuperación al correo registrado; el enlace expira en un tiempo definido. | Alta | Propuesta |
| RF-31 | El administrador puede gestionar usuarios. | El administrador puede acceder a una vista para bloquear o eliminar cuentas de usuario del sistema. | Media | Propuesta |

## Análisis: buenas prácticas

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RF-07 | El sistema detecta nombres que no siguen PEP 8: funciones y variables que no están en snake_case, clases que no están en CapWords, constantes que no están en UPPER_CASE. | En el corpus de prueba detecta al menos el 90% de los casos sembrados y 0 falsos positivos en el archivo limpio. | Alta | Profesora |
| RF-08 | El sistema detecta funciones, clases y módulos sin docstring. | Mismo criterio de corpus que RF-07. | Alta | Profesora |
| RF-09 | El sistema detecta problemas de formato: indentación inconsistente, líneas de más de 99 caracteres, importaciones y variables sin usar. | Mismo criterio de corpus; el administrador puede cambiar los umbrales. | Alta | Profesora |
| RF-10 | El sistema detecta complejidad excesiva: complejidad ciclomática mayor a 10, funciones de más de 50 líneas o anidamiento de más de 4 niveles. | Mismo criterio de corpus; el hallazgo indica la regla de la herramienta que lo originó. | Media | Propuesta |
| RF-11 | El sistema detecta código muerto y duplicado: funciones que nunca se llaman dentro del proyecto y bloques idénticos de 6 líneas o más. | Mismo criterio de corpus. | Media | Propuesta |
| RF-12 | El sistema detecta manejo de errores deficiente: except: sin tipo y except Exception: pass. | Mismo criterio de corpus. | Media | Propuesta |

## Análisis: seguridad básica

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RF-13 | El sistema detecta inyección de código: eval, exec, compile seguido de exec, os.system y subprocess con shell=True aplicados a datos que vienen del usuario. | En el corpus detecta al menos el 90% de los casos sembrados; distingue eval sobre un valor fijo (severidad baja) de eval sobre input() (severidad crítica). | Alta | Profesora |
| RF-14 | El sistema detecta inyección SQL: consultas armadas por concatenación o f-string con datos externos. | Mismo criterio de corpus que RF-13. | Alta | Propuesta |
| RF-15 | El sistema detecta secretos escritos en el código: contraseñas, tokens y llaves de API, por patrón. | Mismo criterio de corpus; el reporte muestra el secreto enmascarado. | Alta | Propuesta |
| RF-16 | El sistema detecta deserialización y funciones inseguras: pickle.load sobre datos externos, yaml.load sin Loader, hashlib.md5 para contraseñas y random para generar tokens. | Mismo criterio de corpus; el hallazgo indica la regla de la herramienta que lo originó. | Alta | Propuesta |
| RF-17 | El sistema detecta dependencias con vulnerabilidades conocidas a partir de requirements.txt. | Con un requirements.txt que fija una versión vulnerable conocida, aparece el hallazgo con su identificador (CVE o GHSA) completo. | Baja | Propuesta |

## Análisis: optimización

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RF-18 | El sistema detecta patrones ineficientes: concatenación de cadenas dentro de un bucle, range(len(x)) para recorrer, búsquedas in sobre listas donde conviene un conjunto, bucles anidados sobre las mismas colecciones y append en bucle donde cabe una comprensión de listas. | Mismo criterio de corpus que RF-07. | Alta | Profesora |
| RF-19 | Para cada hallazgo de optimización, el sistema propone el código optimizado como diff. | El diff se aplica sin conflictos e incluye la justificación del cambio. | Alta | Profesora |
| RF-20 | El sistema mide la mejora cuando es medible: ejecuta la versión original y la propuesta en el entorno aislado con la misma entrada y reporta los tiempos. | Para el caso del corpus reporta tiempos antes y después; si no puede ejecutar, lo indica («no medido») y nunca muestra un número inventado. | Baja | Profesora |

## Capa de inteligencia artificial y validación

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RF-21 | Para cada hallazgo, el sistema genera con el modelo de lenguaje una explicación en español que cita el contexto del proyecto cuando existe. | Con un contexto de prueba que contiene una regla de negocio, la explicación la menciona cuando es relevante. | Alta | Profesora |
| RF-22 | El sistema genera pruebas unitarias (pytest) para la función afectada por una recomendación. | Las pruebas generadas se ejecutan en el entorno aislado y pasan sobre el código original en al menos un caso del corpus. | - | Profesora |
| RF-23 | El sistema valida una recomendación: aplica el diff en el entorno aislado, corre las pruebas y reporta «conserva el comportamiento», «rompe N pruebas» o «no se pudo validar». | En el corpus, una recomendación correcta se marca «conserva» y una recomendación saboteada a propósito se marca «rompe». | Alta | Profesora |
| RF-24 | Cada hallazgo muestra qué lo produjo (regla estática, herramienta externa o modelo de lenguaje) y su nivel de confianza. | El reporte distingue [estático] de [IA]; ningún hallazgo [IA] aparece como verificado si no pasó por RF-23. | Alta | Propuesta |

## Reporte y administración

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RF-25 | El sistema presenta un tablero del análisis: conteo por eje y severidad, lista de hallazgos con archivo y línea, y el detalle de cada uno. | Los conteos del tablero coinciden con la lista de hallazgos. | Alta | Propuesta |
| RF-26 | El usuario puede exportar el reporte en PDF y JSON. | El PDF contiene los mismos hallazgos que la pantalla; el JSON cumple un esquema publicado. | Media | Propuesta |
| RF-27 | El sistema conserva el historial de análisis de un proyecto y muestra cómo cambió entre dos análisis. | Dos análisis del mismo proyecto muestran hallazgos nuevos, resueltos y persistentes. | Baja | Propuesta |
| RF-28 | El administrador configura cuotas y reglas activas: tamaño máximo, análisis por día, umbrales, reglas encendidas o apagadas y proveedor del modelo de lenguaje. | Cambiar un umbral cambia el resultado del siguiente análisis. | Media | Propuesta |

# 2.1.2 Requerimientos no funcionales

1. Criterios de Aceptación Medibles y Duplicados

Ausencia de duplicados: La lista de requerimientos no funcionales (RNF) es concisa y no presenta superposiciones; cada requerimiento aborda un atributo de calidad distinto (aislamiento, tiempo de respuesta, trazabilidad y precisión). Se eliminó un requerimiento sobre infraestructura (Supabase/Vercel) que aparecía duplicado al final del documento. Alta medibilidad general: Los criterios están definidos con límites técnicos exactos para ser medibles. Se establecen límites duros como terminar el análisis en "< 60 segundos" para un proyecto de 50 archivos o 5,000 líneas (RNF-02), la exigencia de "0 hallazgos incompletos" (RNF-03) y pruebas de estrés específicas mediante scripts con bucles infinitos o descargas de red (RNF-01).

2. Qué Falta (Omisiones Detectadas)

Se han integrado a las tablas los requerimientos faltantes para garantizar la viabilidad del sistema en un entorno real. Se incluyeron métricas de concurrencia para soportar múltiples análisis simultáneos sin degradar el tiempo (RNF-05), tiempos de recuperación ante desastres en menos de 15 minutos (RNF-06), seguridad de los datos en tránsito y reposo mediante HTTPS y encriptación (RNF-07), disponibilidad del sistema si fallan servicios externos como GitHub o la IA (RNF-08), y estándares mínimos de compatibilidad de navegadores y accesibilidad web evaluada con Lighthouse (RNF-09 y RNF-10).

3. Qué Sobra (Riesgos de Alcance)

Se redujo la exigencia del requerimiento de precisión declarada (RNF-04). Originalmente exigía que la tasa de falsos positivos se generara 100% de forma automática en cada versión, lo cual añadía demasiada complejidad de infraestructura para un primer prototipo. Ahora se ajustó para permitir que la medición sea manual o semi-automática durante el MVP para ahorrar tiempo de desarrollo.

## Requerimientos no funcionales

| Id | Requerimiento | Criterio de aceptación | Prioridad | Origen |
| --- | --- | --- | --- | --- |
| RNF-01 | Aislamiento de ejecución. | Contenedor sin red, límites de CPU/memoria; se destruye al terminar. | Alta | Propuesta |
| RNF-02 | Tiempo de respuesta. | Análisis estático de hasta 50 archivos o 5,000 líneas termina en < 60 seg. | Alta | Propuesta |
| RNF-03 | Trazabilidad. | Todo hallazgo indica archivo, línea, regla o instrumento. Zero hallazgos incompletos. | Alta | Propuesta |
| RNF-04 | Precisión declarada. | Tasa de detección/falsos positivos se genera y publica (puede ser manual o semi-automático en el MVP). | Media | Propuesta |
| RNF-05 | Concurrencia y Carga. | Soporta al menos 5 análisis simultáneos sin superar 90 seg por análisis. | Media | Propuesta |
| RNF-06 | Recuperación ante desastres. | El sistema puede levantarse completamente en menos de 15 minutos tras falla. | Alta | Propuesta |
| RNF-07 | Seguridad en tránsito y reposo. | Uso de HTTPS para transferencia y encriptación de datos gestionada por Supabase. | Alta | Propuesta |
| RNF-08 | Disponibilidad y Tolerancia a fallos. | Si falla un servicio externo (GitHub, API de IA), el sistema devuelve error sin colapsar. | Alta | Propuesta |
| RNF-09 | Compatibilidad de Navegadores. | La aplicación web funciona sin errores en Chrome, Firefox, Edge y Safari recientes. | Media | Propuesta |
| RNF-10 | Accesibilidad y Rendimiento. | Puntaje en Google Lighthouse de 90+ en Rendimiento y Accesibilidad. | Media | Propuesta |
| RNF-11 | Infraestructura y Costos. | Supabase y Vercel operarán exclusivamente en capas gratuitas o costo aprobado. | Alta | Propuesta |
