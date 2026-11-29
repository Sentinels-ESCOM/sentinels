# SP10-A24 · Glosario final del proyecto Sentinels

**Responsable:** Mariana Flores López  
**Criterio editorial:** una entrada por concepto, orden alfabético y una definición breve por fila. 

**Glosarios revisados:** [Sprint 1](../sprint-01/olivares-glosario.md), [Sprint 3](../sprint-03/ortiz-glosario-s3.md), [Sprint 4](../sprint-04/ortiz-glosario-s4.md), [Sprint 5](../sprint-05/ortiz-glosario-s5.md), [Sprint 6](../sprint-06/ortiz-glosario-s6.md), [Sprint 7](../sprint-07/ortiz-glosario-s7.md), [Sprint 8](../sprint-08/ortiz-glosario-s8.md) y [Sprint 9](../sprint-09/flores-glosario-s9.md), además del [glosario del dominio](../../glosario.md).

## Glosario

| Término | Definición en Sentinels | Fuente |
|---|---|---|
| **Agente de IA** | Componente que consulta contexto y hallazgos mediante herramientas de solo lectura para resumir y priorizar un diagnóstico. | (Olivares Morales, 2026; Ortiz Santillán, 2026d) |
| **Alternativa de corrección** | Propuesta de cambio para un hallazgo que puede compararse con otras antes de recomendar una. | (Ortiz Santillán, 2026e) |
| **Análisis** | Ejecución del motor sobre un proyecto que produce hallazgos y se conserva en su historial. | (Sentinels, 2026b) |
| **Análisis estático** | Revisión del código fuente sin ejecutarlo para encontrar patrones definidos por reglas y herramientas. | (Olivares Morales, 2026) |
| **API** | Interfaz de solicitudes y respuestas con la que la web se comunica con los servicios de Sentinels. | (Olivares Morales, 2026) |
| **Árbol de sintaxis abstracta (AST)** | Representación estructurada del código Python que permite examinar sus construcciones sintácticas. | (Python Software Foundation, s. f.-a) |
| **Arranque en frío** | Inicio de una instancia detenida que puede hacer más lenta la primera respuesta del servicio. | (Render, s. f.-a) |
| **ast.parse()** | Función de Python que analiza el texto del código y devuelve su árbol de sintaxis abstracta sin ejecutarlo. | (Ortiz Santillán, 2026b; Python Software Foundation, s. f.-a) |
| **Caso de uso** | Descripción de cómo una persona interactúa con el sistema para lograr un objetivo, incluidas sus rutas alternativas o de error. | (Flores López, 2026) |
| **Caso sembrado** | Ejemplo preparado con un defecto o condición conocida para comprobar el resultado del analizador. | (Ortiz Santillán, 2026f) |
| **Código de error** | Valor que identifica una falla y ayuda a distinguir su causa en una respuesta o registro. | (Ortiz Santillán, 2026f) |
| **Código de salida** | Número que devuelve un proceso al finalizar; en las pruebas del proyecto sirve para comprobar su ejecución. | (Python Software Foundation, s. f.-d) |
| **Código muerto** | Fragmento de código que no se usa en las rutas observadas y que puede señalarse para revisión. | (Ortiz Santillán, 2026b) |
| **Código optimizado** | Código que reduce trabajo o recursos sin alterar el comportamiento esperado. | (Ortiz Santillán, 2026f) |
| **Complejidad ciclomática** | Número de caminos independientes de un bloque de código, usado para estimar su dificultad de prueba. | (Radon, s. f.) |
| **Comprensión de listas** | Expresión de Python que construye una lista a partir de un iterable, con una transformación o condición opcional. | (Python Software Foundation, s. f.-c) |
| **Consentimiento** | Aceptación informada del usuario para que el sistema utilice servicios de IA sobre su proyecto y contexto. | (Ortiz Santillán, 2026a) |
| **Contenedor** | Entorno que empaqueta una aplicación y sus dependencias con límites configurables de ejecución. | (Docker, s. f.-b) |
| **Contexto** | Texto opcional sobre reglas de negocio, requerimientos y casos de uso que acompaña al código de un proyecto. | (Sentinels, 2026b) |
| **Contrato de API** | Especificación compartida entre la web y la API que define rutas, operaciones, datos de entrada, respuestas y errores; Sentinels la documenta con OpenAPI. | (Toribio Segura, 2026) |
| **Corpus** | Conjunto de archivos de prueba con defectos conocidos y casos limpios para medir las reglas del analizador. | (Sentinels, 2026b) |
| **Corrección saboteada** | Cambio que elimina la señal del hallazgo pero rompe el comportamiento esperado, usado para comprobar la fuerza de las pruebas. | (Ortiz Santillán, 2026e) |
| **Corrida** | Ejecución concreta de un programa o prueba de la que se registra el resultado observado. | (Ortiz Santillán, 2026f) |
| **Cuota** | Límite de análisis o consultas permitido a una cuenta durante un periodo definido. | (Ortiz Santillán, 2026a) |
| **Cuota atómica** | Comprobación y consumo de cuota realizados como una sola operación para evitar exceder el límite ante solicitudes simultáneas. | (Ortiz Santillán, 2026c) |
| **Desbordamiento** | Contenido de una pantalla que rebasa el espacio disponible y provoca recortes o desplazamiento no deseado. | (Mozilla, s. f.) |
| **Deserialización insegura** | Conversión de datos no confiables en objetos sin controles suficientes, con riesgo de alterar el comportamiento del programa. | (MITRE, s. f.-b) |
| **Despliegue** | Publicación de una versión de la web o la API en el entorno donde se puede utilizar. | (Render, s. f.-b) |
| **Diagnóstico preliminar** | Resultado acotado a las reglas e instrumentos declarados por Sentinels; no equivale a una auditoría exhaustiva. | (Sentinels, 2026b) |
| **Diff** | Representación de las líneas añadidas y retiradas entre dos versiones de código. | (Git, s. f.) |
| **Eje** | Categoría de análisis que agrupa reglas, como buenas prácticas, seguridad u optimización. | (Sentinels, 2026b) |
| **Endpoint** | Dirección y operación de la API que recibe una solicitud y devuelve una respuesta definida. | (Ortiz Santillán, 2026a) |
| **Enmascarar** | Ocultar parte de un dato sensible antes de mostrarlo o registrarlo. | (Amazon Web Services, s. f.) |
| **Entrada fija** | Dato de prueba mantenido igual entre corridas para poder comparar sus resultados. | (Ortiz Santillán, 2026f) |
| **Entropía** | Medida de imprevisibilidad que ayuda a identificar posibles secretos en el código. | (National Institute of Standards and Technology, s. f.) |
| **Esqueleto de carga** | Estructura visual provisional que ocupa el lugar del contenido mientras se reciben datos. | (Microsoft, s. f.) |
| **Esquema JSON** | Conjunto de reglas sobre campos, tipos y valores admitidos en datos JSON. | (JSON Schema, s. f.) |
| **eval** | Función de Python que evalúa una expresión; al recibir contenido no confiable puede ejecutar código arbitrario. | (Python Software Foundation, s. f.-b) |
| **Falso positivo** | Hallazgo que señala un defecto donde la referencia de prueba indica que no existe. | (Sentinels, 2026b) |
| **Fragmento** | Porción delimitada del código o contexto que se consulta para explicar un hallazgo. | (Ortiz Santillán, 2026c) |
| **Hallazgo** | Resultado de una regla con ubicación, instrumento, severidad y explicación del problema detectado. | (Sentinels, 2026b) |
| **Herramienta de solo lectura** | Función del agente que consulta hallazgos, código o contexto sin modificar los datos del proyecto. | (Ortiz Santillán, 2026d) |
| **Íconos Lucide** | Biblioteca de iconos usada para representar acciones y estados de la interfaz web. | (Lucide, s. f.; Sentinels, 2026a) |
| **Indicador de estado** | Mensaje o elemento visual que comunica espera, progreso, finalización o error de una operación. | (World Wide Web Consortium, 2023) |
| **Instrucción incrustada** | Orden incluida en código o contexto que la IA debe tratar como dato y no como instrucción de mayor autoridad. | (OWASP GenAI Security Project, s. f.) |
| **Instrumento** | Origen de un hallazgo: regla estática, herramienta externa o modelo de IA. | (Sentinels, 2026b) |
| **Inyección SQL** | Manipulación de una consulta a la base de datos mediante entrada no confiable incorporada al SQL. | (OWASP Foundation, s. f.-c) |
| **Lighthouse** | Herramienta que audita automáticamente aspectos de una página, entre ellos accesibilidad y rendimiento. | (Chrome for Developers, s. f.) |
| **Matriz de confusión** | Tabla que cruza la clase esperada con la predicha para mostrar aciertos y tipos de error de clasificación. | (scikit-learn, s. f.) |
| **Métrica de calidad** | Medida con criterio y fórmula definidos para evaluar una característica del sistema. | (Ortiz Santillán, 2026d) |
| **Migración** | Cambio versionado de la estructura o políticas de la base de datos. | (Supabase, s. f.) |
| **Modelo activo** | Modelo de IA configurado para atender las solicitudes actuales del sistema. | (Flores López, 2026) |
| **Monorepo** | Repositorio único que contiene la web, la API, las pruebas y la documentación del proyecto. | (Olivares Morales, 2026) |
| **Mutación de salida** | Prueba de la medición que descarta a propósito los hallazgos de una regla y comprueba que solo su fila baje en la tabla de detección. | (Sentinels, 2026f) |
| **npm** | Gestor de paquetes usado para instalar dependencias y ejecutar comandos de la web. | (npm, s. f.) |
| **Patrón ineficiente** | Forma de código que realiza trabajo innecesario para obtener el mismo resultado. | (Ortiz Santillán, 2026e) |
| **Plan de calidad** | Acuerdo previo sobre qué se probará, cómo se registrarán los resultados y con qué criterios se evaluarán. | (Flores López, 2026; Sentinels, 2026d) |
| **Precisión** | En una clasificación binaria, positivos correctos divididos entre todos los positivos predichos; el informe debe declarar otra fórmula si usa «aciertos globales». | (scikit-learn, s. f.) |
| **Proveedor simulado** | Sustituto del servicio de IA que entrega respuestas controladas para probar el sistema sin llamadas reales. | (Ortiz Santillán, 2026d) |
| **Proyecto** | Conjunto de archivos Python y contexto opcional que pertenece a una cuenta y se analiza en Sentinels. | (Sentinels, 2026b) |
| **Prueba de mutación** | Comprobación de una prueba al alterar deliberadamente una condición del código y verificar que el resultado falle. | (Sentinels, 2026c) |
| **Prueba unitaria** | Prueba automatizada de una unidad de código con entradas y resultados esperados. | (Ortiz Santillán, 2026e) |
| **pytest** | Herramienta usada para ejecutar y verificar pruebas automatizadas del código Python. | (pytest, s. f.) |
| **Recomendación** | Propuesta de modificación para resolver un hallazgo que se muestra sin aplicarse automáticamente. | (Sentinels, 2026b) |
| **Recomendación validada** | Propuesta cuyo cambio se ejecutó en el entorno aislado y superó las pruebas previstas. | (Sentinels, 2026b) |
| **Regla** | Comprobación concreta y declarada que el motor aplica al código dentro de un eje. | (Sentinels, 2026b) |
| **Regla activa** | Regla habilitada para participar en los análisis nuevos. | (Flores López, 2026) |
| **Regla de negocio** | Restricción o condición del dominio que el sistema extrae del contexto para relacionarla con el código. | (Flores López, 2026) |
| **Render** | Plataforma donde se despliega y aloja la API de Sentinels. | (Sentinels, 2026e; Render, s. f.-b) |
| **Requerimiento funcional** | Comportamiento que el sistema debe ofrecer para satisfacer una necesidad expresada. | (Flores López, 2026) |
| **RLS (seguridad por fila)** | Políticas de la base de datos que restringen las filas accesibles según el usuario y la operación. | (PostgreSQL Global Development Group, s. f.) |
| **Ruff** | Herramienta que revisa código Python conforme a reglas configuradas y produce diagnósticos. | (Astral, s. f.) |
| **Salida de Ruff** | Diagnósticos que Ruff devuelve al revisar código Python, con las infracciones de reglas configuradas. | (Astral, s. f.; Ortiz Santillán, 2026b) |
| **Sandbox (entorno aislado)** | Contenedor desechable, sin red y con límites de CPU, memoria y tiempo para ejecutar código de terceros fuera del proceso de la API. | (Docker, s. f.-a; Olivares Morales, 2026; Sentinels, 2026b) |
| **Secreto** | Credencial o clave confidencial, como un token o contraseña, que no debe exponerse. | (OWASP Foundation, s. f.-b) |
| **Servidor dormido** | Instancia de servicio detenida por inactividad que debe volver a iniciarse cuando recibe una solicitud. | (Ortiz Santillán, 2026f; Render, s. f.-a) |
| **Severidad** | Nivel de impacto de un hallazgo; Sentinels usa crítica, alta, media y baja. | (Sentinels, 2026b) |
| **shadcn/ui** | Conjunto de componentes de interfaz cuyo código se incorpora y adapta dentro de la web. | (shadcn, s. f.; Sentinels, 2026a) |
| **Sintaxis** | Reglas que determinan cómo se estructura una expresión válida de un lenguaje de programación. | (Python Software Foundation, s. f.-a) |
| **SMTP (Simple Mail Transfer Protocol)** | Protocolo empleado para transferir correo electrónico entre sistemas. | (Klensin, 2008) |
| **Sprint** | Periodo breve de trabajo con objetivos y entregables acordados para el equipo. | (Schwaber & Sutherland, 2020) |
| **Tasa de detección** | Defectos reales identificados divididos entre todos los defectos reales del conjunto de referencia; equivale al *recall* en esa medición. | (scikit-learn, s. f.) |
| **Tiempo agotado** | Interrupción de una operación al superar el límite de duración establecido. | (Python Software Foundation, s. f.-d) |
| **Token** | Credencial que autoriza una solicitud a un servicio y debe protegerse como secreto. | (GitHub, s. f.) |
| **Validación** | Comprobación de que el producto o un resultado satisface las necesidades y criterios previstos. | (International Software Testing Qualifications Board, s. f.) |
| **Vercel** | Plataforma donde se despliega la web de Sentinels. | (Sentinels, 2026e; Vercel, s. f.) |
| **Vitest** | Herramienta que ejecuta pruebas automatizadas de la web en JavaScript o TypeScript. | (Vitest, s. f.) |
| **Zip bomb** | Archivo comprimido preparado para expandirse en exceso y agotar recursos al procesarlo. | (MITRE, s. f.-a) |
| **Zip Slip** | Extracción de un archivo comprimido con rutas manipuladas que intentan escribir fuera del destino permitido. | (OWASP Foundation, s. f.-a; Sentinels, 2026c) |

## Consolidaciones y exclusiones

| Entrada de origen | Decisión y motivo |
|---|---|
| **Entorno aislado** (Sprints 1, 6 y 7), **sandbox** (Sprint 1) | Una sola entrada visible como «Sandbox (entorno aislado)»; las definiciones describían el mismo concepto. |
| **Agente** (Sprint 6) | Se reúne con «Agente de IA» (Sprint 1) por tratarse del mismo componente del proyecto. |
| **Tasa de detección** (Sprints 4 y 8) | Una sola entrada y una fórmula explícita; evitamos dos definiciones para la misma métrica. |
| **Falso positivo**, **corpus**, **severidad** y otros términos repetidos en `docs/glosario.md` | Una sola definición adaptada al sentido del proyecto. |
| **Desplegado** (Sprint 8) | Se reúne con «Despliegue» porque expresa el estado resultante de la misma operación. |
| **Orden escondida** (Sprint 6) | Se reúne con «Instrucción incrustada»; era una formulación informal del mismo riesgo de inyección de instrucciones. |
| **Texto ast.parse** y **Texto ruff** (Sprint 4) | Se corrigen como «ast.parse()» y «Salida de Ruff»; la primera es una función y la segunda es el resultado de una herramienta. |
| **Node Package Manager (npm)** (Sprint 4) | Se usa el nombre `npm`, tal como aparece en la documentación oficial del gestor de paquetes. |
| **Render** como proceso visual (Sprint 5) | Se conserva el término con la acepción de nombre propio de la plataforma de alojamiento usada por Sentinels; la acepción original describía otro concepto válido. |
| **Migración** como traslado de datos (Sprint 3) | Se usa la acepción de cambio versionado de la base de datos que corresponde a los archivos de `supabase/migrations/`; la fuente de Ortiz definía el traslado de datos. |
| **eval** como función de JavaScript (Sprint 5) | Se corrige la definición para Python y se conserva el término: el corpus del Sprint 1 contiene casos de `eval` inseguro. |
| **Mutación (apagar una regla y ver que baja su fila)** (Sprint 5) | Se define como «Mutación de salida» a partir de la medición del Sprint 5. «Prueba de mutación» conserva la acepción distinta usada en ADR-0006. |
| **SUS (System Usability Scale)** (Sprint 6) | Se retira del glosario final porque el instrumento aplicado en el Sprint 10 usa cinco tareas y ocho escalas propias, no el cuestionario SUS de diez ítems. |
| **Prueba de carga** y **prueba de estrés** (Sprint 5) | Se retiran porque SP10-A06 quedó fuera del alcance final por decisión registrada en la guía del Sprint 10. |
| **Plan de validación**, **plan de gestión de configuraciones**, **plan de mantenimiento** y **plan de desarrollo personal** (Sprint 9) | Se retiran porque no nombran componentes ni entregables vigentes del producto final; su única fuente era una referencia genérica a diapositivas sin datos bibliográficos suficientes. |
| **Servicio por uso** (Sprint 8) | Se retira porque describe un modelo comercial del proveedor, no una función ni una medición entregada por Sentinels. |
| **Branch**, **CI**, **commit**, **conflicto de integración**, **develop**, **etiqueta** y **PR** (Sprints 3 y 4) | Se retiran del glosario del documento final por ser vocabulario del flujo interno de Git, no términos necesarios para entender el producto o sus resultados. |
| **Arrastres** y **auditoría** como revisión de actividades (Sprints 4 y 5) | Se retiran por pertenecer al seguimiento interno del equipo; «diagnóstico preliminar» conserva la distinción respecto de una auditoría completa del código. |

## Referencias (APA 7)

Amazon Web Services. (s. f.). *¿Qué es el enmascaramiento de datos?* https://aws.amazon.com/es/what-is/data-masking/

Astral. (s. f.). *Rules*. Ruff. https://docs.astral.sh/ruff/rules/

Chrome for Developers. (s. f.). *Introducción a Lighthouse*. https://developer.chrome.com/docs/lighthouse/overview?hl=es

Docker. (s. f.-a). *None network driver*. https://docs.docker.com/engine/network/drivers/none/

Docker. (s. f.-b). *What is a container?* https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/

Flores López, M. (2026). *Glosario del Sprint 9* [Documento interno]. [docs/insumos/sprint-09/flores-glosario-s9.md](../sprint-09/flores-glosario-s9.md).

Git. (s. f.). *Git diff*. https://git-scm.com/docs/git-diff

GitHub. (s. f.). *Managing your personal access tokens*. https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens

International Software Testing Qualifications Board. (s. f.). *Validation*. ISTQB Glossary. https://glossary.istqb.org/en_US/term/validation

JSON Schema. (s. f.). *JSON Schema: The official website*. https://json-schema.org/

Klensin, J. (2008). *Simple mail transfer protocol* (RFC 5321). RFC Editor. https://www.rfc-editor.org/rfc/rfc5321.html

Lucide. (s. f.). *What is Lucide?* https://lucide.dev/guide/

Microsoft. (s. f.). *Skeleton preview*. Fluent 2 Design System. https://fluent2.microsoft.design/components/web/react/core/skeleton/usage/

MITRE. (s. f.-a). *CWE-409: Improper handling of highly compressed data (data amplification)*. https://cwe.mitre.org/data/definitions/409.html

MITRE. (s. f.-b). *CWE-502: Deserialization of untrusted data*. https://cwe.mitre.org/data/definitions/502.html

Mozilla. (s. f.). *Contenido desbordado*. MDN Web Docs. https://developer.mozilla.org/es/docs/Learn_web_development/Core/Styling_basics/Overflow

National Institute of Standards and Technology. (s. f.). *Entropy*. CSRC Glossary. https://csrc.nist.gov/glossary/term/entropy

npm. (s. f.). *About npm*. https://docs.npmjs.com/about-npm/index.html

Olivares Morales, M. F. (2026). *Glosario del proyecto* [Documento interno]. [docs/insumos/sprint-01/olivares-glosario.md](../sprint-01/olivares-glosario.md).

Ortiz Santillán, H. M. (2026a). *Glosario del Sprint 3* [Documento interno]. [docs/insumos/sprint-03/ortiz-glosario-s3.md](../sprint-03/ortiz-glosario-s3.md).

Ortiz Santillán, H. M. (2026b). *Glosario del Sprint 4* [Documento interno]. [docs/insumos/sprint-04/ortiz-glosario-s4.md](../sprint-04/ortiz-glosario-s4.md).

Ortiz Santillán, H. M. (2026c). *Glosario del Sprint 5* [Documento interno]. [docs/insumos/sprint-05/ortiz-glosario-s5.md](../sprint-05/ortiz-glosario-s5.md).

Ortiz Santillán, H. M. (2026d). *Glosario del Sprint 6* [Documento interno]. [docs/insumos/sprint-06/ortiz-glosario-s6.md](../sprint-06/ortiz-glosario-s6.md).

Ortiz Santillán, H. M. (2026e). *Glosario del Sprint 7* [Documento interno]. [docs/insumos/sprint-07/ortiz-glosario-s7.md](../sprint-07/ortiz-glosario-s7.md).

Ortiz Santillán, H. M. (2026f). *Glosario del Sprint 8* [Documento interno]. [docs/insumos/sprint-08/ortiz-glosario-s8.md](../sprint-08/ortiz-glosario-s8.md).

OWASP Foundation. (s. f.-a). *Path traversal prevention cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.html

OWASP Foundation. (s. f.-b). *Secrets management cheat sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html

OWASP Foundation. (s. f.-c). *SQL injection*. https://community.owasp.org/attacks/SQL_Injection

OWASP GenAI Security Project. (s. f.). *Prompt injection*. https://genai.owasp.org/glossary/prompt-injection/

PostgreSQL Global Development Group. (s. f.). *Row security policies*. PostgreSQL Documentation. https://www.postgresql.org/docs/17/ddl-rowsecurity.html

pytest. (s. f.). *How to invoke pytest*. https://docs.pytest.org/en/stable/how-to/usage.html

Python Software Foundation. (s. f.-a). *ast—Abstract syntax trees*. Python Documentation. https://docs.python.org/3/library/ast.html

Python Software Foundation. (s. f.-b). *Built-in functions*. Python Documentation. https://docs.python.org/3/library/functions.html#eval

Python Software Foundation. (s. f.-c). *Data structures*. Python Tutorial. https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions

Python Software Foundation. (s. f.-d). *subprocess—Subprocess management*. Python Documentation. https://docs.python.org/3/library/subprocess.html

Radon. (s. f.). *Introduction to code metrics*. https://radon.readthedocs.io/en/latest/intro.html

Render. (s. f.-a). *Deploy for free*. https://render.com/docs/free

Render. (s. f.-b). *Deploying on Render*. https://render.com/docs/deploys

Schwaber, K., & Sutherland, J. (2020). *La Guía Scrum: La guía definitiva de Scrum: Las reglas del juego*. https://scrumguides.org/docs/scrumguide/v2020/2020-Scrum-Guide-Spanish-Latin-South-American.pdf

scikit-learn. (s. f.). *Metrics and scoring: Quantifying the quality of predictions*. https://scikit-learn.org/stable/modules/model_evaluation.html

Sentinels. (2026a). *Convenciones del proyecto* [Documento interno]. [docs/convenciones.md](../../convenciones.md).

Sentinels. (2026b). *Glosario del dominio* [Documento interno]. [docs/glosario.md](../../glosario.md).

Sentinels. (2026c). *Límites de entrada (ADR-0006)* [Documento interno]. [docs/decisiones/ADR-0006-limites-de-entrada.md](../../decisiones/ADR-0006-limites-de-entrada.md).

Sentinels. (2026d). *Plan de pruebas de usabilidad de Sentinels* [Documento interno]. [docs/insumos/sprint-09/flores-plan-usabilidad-s9.md](../sprint-09/flores-plan-usabilidad-s9.md).

Sentinels. (2026e). *README del proyecto Sentinels* [Documento interno]. [README.md](../../../README.md).

Sentinels. (2026f). *Tabla de detección de seguridad y mutación (SP5-A01.5)* [Documento interno]. [docs/insumos/sprint-05/vera-seguridad-s5.md](../sprint-05/vera-seguridad-s5.md).

shadcn. (s. f.). *Introduction*. https://ui.shadcn.com/docs

Supabase. (s. f.). *Deploy database migrations*. Supabase Docs. https://supabase.com/docs/guides/deployment/database-migrations

Toribio Segura, A. J. (2026). *Contrato de la API v0.8 (SP8-A13)* [Documento interno]. [docs/insumos/sprint-08/toribio-api-s8.md](../sprint-08/toribio-api-s8.md).

Vercel. (s. f.). *Vercel documentation*. https://vercel.com/docs

Vitest. (s. f.). *Getting started*. https://vitest.dev/guide/

World Wide Web Consortium. (2023). *Understanding success criterion 4.1.3: Status messages*. Web Accessibility Initiative. https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html
