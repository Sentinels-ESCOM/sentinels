**Glosario del Sprint 6** 

**Objetivo:** Definir los términos técnicos nuevos que se utilizan en el Sprint 6 mediante explicaciones breves y claras, para facilitar la comprensión del documento.

**Términos agregados:**

* **Agente:** programa que actúa para cumplir un objetivo y puede consultar información o usar herramientas para completar una tarea; en Sentinels, el agente resume el diagnóstico y prioriza hallazgos mediante herramientas de solo lectura (National Institute of Standards and Technology \[NIST\], s. f.; Sentinels, 2026).   
* **Contenedor (Docker):** entorno aislado que empaqueta y ejecuta una aplicación con sus dependencias; Docker permite controlar aspectos como la red, el sistema de archivos y los recursos asignados al contenedor (Docker, s. f.).   
* **Corpus:** conjunto organizado de archivos de ejemplo que se usa para probar el analizador con casos conocidos; en Sentinels, los archivos del corpus permiten comprobar qué reglas detecta el motor y comparar los resultados esperados con los obtenidos (Sentinels, 2026).   
* **Desbordamiento:** situación en la que el contenido de un elemento web rebasa el espacio disponible horizontal o verticalmente; puede provocar que una página sea más ancha que la ventana y aparezca desplazamiento no deseado (Mozilla, s. f.).   
* **Entorno aislado (sandbox):** entorno restringido donde se ejecuta código con límites de seguridad para reducir su acceso al sistema; para el prototipo de Sentinels se plantea un contenedor sin red, con límites de recursos, usuario sin privilegios y eliminación al terminar (Docker, s. f.; Sentinels, 2026).   
* **Herramienta de solo lectura:** función que permite al agente consultar información como: la lista de hallazgos, un fragmento de archivo o el contexto sin modificar archivos, cambiar datos ni ejecutar el código analizado (Sentinels, 2026).   
* **Lighthouse:** herramienta automatizada y de código abierto que audita páginas web y genera informes sobre aspectos como rendimiento, accesibilidad y SEO; en este proyecto puede usarse para revisar la accesibilidad de la interfaz (Chrome for Developers, s. f.).   
* **Métrica de calidad:** medida definida para evaluar una característica del software con un valor o una fórmula, de modo que sus resultados puedan compararse y apoyar la evaluación de la calidad del producto (International Organization for Standardization & International Electrotechnical Commission \[ISO/IEC\], 2023).   
* **Orden escondida:** instrucción maliciosa incluida dentro de contenido que el modelo debe analizar y que intenta cambiar su comportamiento o hacer que ignore sus instrucciones originales; corresponde a un caso de inyección indirecta de instrucciones (*indirect prompt injection*) (OWASP GenAI Security Project, s. f.).   
* **Proveedor simulado:** sustituto de un servicio real que devuelve respuestas controladas para probar el comportamiento del sistema sin depender del proveedor externo ni realizar llamadas reales; en las pruebas de Sentinels permite comprobar las respuestas y los errores esperados de la capa de IA (Fowler, 2006; Sentinels, 2026).   
* **SUS (System Usability Scale):** cuestionario estandarizado de diez afirmaciones con respuestas tipo Likert que permite obtener una puntuación global de usabilidad de 0 a 100; no debe interpretarse como un porcentaje de tareas completadas (Brooke, 1996). 

**Referencias** 

Brooke, J. (1996). SUS: A quick and dirty usability scale. En P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.

Chrome for Developers. (s. f.). *Introducción a Lighthouse*. [https\://developer.chrome.com/docs/lighthouse/overview?hl=es](https://developer.chrome.com/docs/lighthouse/overview?hl=es)

Docker. (s. f.). *What is a container?* Docker Docs. [https\://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)

Fowler, M. (2006, 17 de enero). *Test double*. [https\://martinfowler.com/bliki/TestDouble.html](https://martinfowler.com/bliki/TestDouble.html)

International Organization for Standardization, & International Electrotechnical Commission. (2023). *ISO/IEC 25010:2023: Systems and software engineering—Systems and software Quality Requirements and Evaluation (SQuaRE)—Product quality model*. [https\://www\.iso.org/standard/78176.html](https://www.iso.org/standard/78176.html)

Mozilla. (s. f.). *Contenido desbordado*. MDN Web Docs. [https\://developer.mozilla.org/es/docs/Learn\_web\_development/Core/Styling\_basics/Overflow](https://developer.mozilla.org/es/docs/Learn_web_development/Core/Styling_basics/Overflow)

National Institute of Standards and Technology. (s. f.). *Agent*. CSRC Glossary. [https\://csrc.nist.gov/glossary/term/agent](https://csrc.nist.gov/glossary/term/agent)

OWASP GenAI Security Project. (s. f.). *Prompt injection*. [https\://genai.owasp.org/glossary/prompt-injection/](https://genai.owasp.org/glossary/prompt-injection/)

Sentinels. (2026). *Insumos del Sprint 6* \[Archivo LEEME.md\]. GitHub. [https\://github.com/luisfernandomtzg/sentinels/blob/develop/docs/insumos/sprint-06/LEEME.md](https://github.com/luisfernandomtzg/sentinels/blob/develop/docs/insumos/sprint-06/LEEME.md)

