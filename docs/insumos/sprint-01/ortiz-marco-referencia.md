# MARCO DE REFERENCIA: BUENAS PRÁCTICAS Y SEGURIDAD BÁSICA EN PYTHON

El desarrollo de software requiere considerar aspectos relacionados con la calidad, legibilidad, mantenimiento y seguridad del código fuente. En el caso del lenguaje Python, existen guías y estándares que permiten establecer convenciones para escribir programas comprensibles y consistentes, así como marcos de referencia que ayudan a identificar riesgos de seguridad durante el desarrollo.

## BUENAS PRÁCTICAS

### ¿Qué son las buenas prácticas en Python?

Las buenas prácticas en Python son pautas y recomendaciones que los desarrolladores siguen para escribir código limpio, legible y eficiente. La estructura debe ser ordenada para programar en cualquier lenguaje, pero además es conveniente mantener un estilo y seguir las siguientes buenas prácticas para facilitar la localización de los posibles errores.

Al seguir estándares y pautas de estilo, el código se vuelve más claro y fácil de entender tanto para el propio programador como para otros que puedan colaborar o revisar el código en el futuro.

Facilita la colaboración a la hora de trabajar en equipo. Cuando varios desarrolladores trabajan juntos en un proyecto, seguir las mismas buenas prácticas hace que sea más sencillo entender y modificar el código de los demás.

Siguiendo buenas prácticas, se puede mejorar la eficiencia del código y evitar prácticas que puedan ralentizar su ejecución innecesariamente.

Algunas de las principales ventajas de las buenas prácticas en Python son:

- **Mejora de la legibilidad del código:** consigue un código legible.
- **Optimización del rendimiento:** evita una ralentización innecesaria.
- **Trabajo en equipo:** hace posible la colaboración entre desarrolladores.

En Python, estas recomendaciones se encuentran documentadas principalmente en las propuestas de mejora conocidas como Python Enhancement Proposals (PEP). Entre ellas destacan PEP 8, que establece convenciones de estilo, y PEP 257, que describe las convenciones para escribir cadenas de documentación o docstrings.

## PEP 8: guía de estilo para código Python

PEP 8 es una guía que establece convenciones para escribir código Python de forma consistente y legible. Fue elaborada por Guido van Rossum, Barry Warsaw y Alyssa Coghlan. Su propósito es facilitar que el código sea comprendido y mantenido por diferentes desarrolladores. La guía incluye recomendaciones relacionadas con la organización del código, la indentación, los nombres de identificadores, los espacios en blanco, los comentarios y la estructura de las instrucciones.

| **ASPECTO** | **RECOMENDACIÓN** |
|---|---|
| **Indentación** | Utilizar cuatro espacios por nivel de indentación. |
| **Nombres de funciones y variables** | Utilizar `snake_case`. |
| **Nombres de clases** | Utilizar `CapWords` o `PascalCase`. |
| **Longitud de línea** | Recomienda un máximo de 79 caracteres para código. |
| **Imports al inicio** | Agruparlas y organizarlas al inicio del archivo. |
| **Líneas en blanco** | Separar funciones, clases y bloques para facilitar la lectura. |
| **Espacios** | Usar espacios correctamente alrededor de operadores y después de comas. |
| **Nombres** | Utilizar nombres claros y seguir las convenciones de Python. |
| **Comparaciones** | Usar `is` o `is not` para comparar con `None`, `True` y `False`. |
| **Comillas** | Mantener un uso consistente de comillas en las cadenas. |
| **Docstrings** | Documentar funciones, clases y módulos mediante docstrings. |

## PEP 257: convenciones de documentación

PEP 257 establece recomendaciones para escribir docstrings, que son cadenas de texto utilizadas para documentar módulos, clases, funciones y métodos en Python. Estas cadenas se colocan al inicio de la definición correspondiente y pueden consultarse mediante el atributo especial `__doc__`.

**Ejemplo:**

```python
def calcular_promedio(calificaciones):
    """Calcula el promedio de una lista de calificaciones."""
    return sum(calificaciones) / len(calificaciones)

En el ejemplo, el docstring describe la finalidad de la función. Una documentación más detallada podría incluir los parámetros recibidos, el valor de retorno y las excepciones que pueden producirse.

# SEGURIDAD BÁSICA EN PYTHON

La seguridad de Python implica mantener el código, las bibliotecas y los entornos a salvo de ataques. Esto incluye escribir código seguro, comprobar dependencias y añadir reglas de protección. CI/CD pipelines.

Dado que Python es común en automatización, ciencia de datos y sistemas backend, suele ser blanco de ataques. Las comprobaciones de entrada deficientes o los paquetes PyPI inseguros pueden provocar problemas como fugas de datos o ejecución remota de código.

Para mantenerse protegidos, los equipos a menudo utilizan herramientas de análisis estático, escáneres de la cadena de suministro y IaC security. Plataformas que verifican los repositorios antes de la implementación. Además, incorporar estas herramientas en las primeras etapas del desarrollo ayuda a detectar riesgos antes de que se agraven.

Python es uno de los principales lenguajes utilizados en ciberseguridad por su sencillez, flexibilidad y su gran cantidad de bibliotecas útiles. Los ingenieros de seguridad lo utilizan para:

- Automatizar los análisis de vulnerabilidades y registros.
- Detectar malware y analizar archivos sospechosos.
- Probar API y conexiones de red.
- Desarrollar herramientas de seguridad interna.

Además, Python ayuda a los equipos de DevSecOps a automatizar el trabajo manual y a reaccionar más rápido ante nuevas amenazas. Sin embargo, esta capacidad también conlleva riesgos. Los scripts mal escritos pueden exponer contraseñas o sistemas internos. Por lo tanto, es importante seguir las mejores prácticas de seguridad de Python desde la primera línea de código.

# OWASP Top 10

El Proyecto Abierto de Seguridad de Aplicaciones Web, u OWASP, es una organización internacional sin ánimo de lucro dedicada a la [seguridad de las aplicaciones web](https://www.cloudflare.com/learning/security/what-is-web-application-security/). Uno de los principios fundamentales de OWASP es que todos sus materiales sean de libre acceso y fácilmente accesibles en su sitio web, lo que permite a cualquiera [mejorar la seguridad de su propia aplicación web](https://www.cloudflare.com/the-net/state-application-security/). Los materiales que ofrecen incluyen documentación, herramientas, vídeos y foros. Quizás su proyecto más conocido sea el OWASP Top 10.

El Top 10 de OWASP es un informe actualizado de forma regular que subraya las preocupaciones de seguridad en el caso de la seguridad de las aplicaciones web, centrándose en los 10 riesgos más vitales. El informe es confeccionado por un equipo de expertos en seguridad de todo el mundo. OWASP se refiere al Top 10 como un "documento de conscienciación" en el que se recomienda que todas las compañías incorporen el informe en sus procesos con el fin de minimizar y/o mitigar los riesgos de seguridad.

Los riesgos de seguridad recogidos en el informe OWASP Top 10 de 2017 son:

| OWASP Top 10 | Descripción |
|---|---|
| **Pérdida de control de acceso** | Permite acceder a información o funciones sin la autorización correspondiente. |
| **Fallos criptográficos** | Ocurren cuando los datos sensibles no están protegidos adecuadamente. |
| **Inyección** | Permite introducir datos maliciosos que pueden ser interpretados o ejecutados por la aplicación. |
| **Diseño no seguro** | Problemas de seguridad originados desde el diseño de la aplicación. |
| **Mala configuración de la seguridad** | Configuraciones incorrectas o inseguras pueden dejar expuesta la aplicación. |
| **Componentes vulnerables y obsoletos** | Uso de componentes, librerías o frameworks con vulnerabilidades conocidas. |
| **Fallos de identificación y autenticación** | Problemas para verificar correctamente la identidad de los usuarios. |
| **Fallos de integridad de software y datos** | Falta de protección frente a modificaciones no autorizadas del software o los datos. |
| **Fallos de registro y supervisión de seguridad** | No registrar o detectar adecuadamente eventos y ataques de seguridad. |
| **Falsificación de solicitudes del lado del servidor** | Permite que un atacante haga que el servidor solicite recursos que no debería consultar. |

# CWE de inyección

Common Weakness Enumeration (CWE) es un catálogo que identifica y clasifica debilidades comunes de seguridad en el software. A diferencia de OWASP Top 10, que agrupa riesgos en categorías generales, CWE permite identificar tipos específicos de debilidades.

La inyección ocurre cuando datos proporcionados por una fuente no confiable son incorporados a una instrucción que posteriormente interpreta otro componente, como un motor de base de datos o un intérprete de comandos. Si los datos no se manejan de manera segura, pueden modificar la operación prevista del programa (OWASP Foundation, 2021).

Algunas debilidades relevantes para esta investigación son las siguientes:

| Identificador | Debilidad | Ejemplo de riesgo en Python |
|---|---|---|
| **CWE-89** | Neutralización incorrecta de elementos especiales utilizados en comandos SQL. | Construir consultas SQL concatenando directamente datos proporcionados por el usuario. |
| **CWE-78** | Neutralización incorrecta de elementos especiales utilizados en comandos del sistema operativo. | Construir comandos de shell con datos externos sin validación adecuada. |
| **CWE-94** | Control inadecuado de la generación de código. | Ejecutar código construido dinámicamente a partir de entradas no confiables. |
| **CWE-95** | Evaluación incorrecta de expresiones controladas externamente. | Utilizar `eval()` sobre cadenas que provienen de fuentes no confiables. |

# REFERENCIAS

Cloudflare. (s. f.). *¿Qué es OWASP? ¿Qué es el OWASP Top 10?* https://www.cloudflare.com/es-es/learning/security/threats/owasp-top-10/

El Pythonista. (2026). *PEP 8 — Estilo Python sin sufrir, con ruff y black*. https://elpythonista.com/pep8-estilo-python

MITRE. (s. f.). *Common Weakness Enumeration (CWE).* https://cwe.mitre.org/

OpenWebinars. (2023, 20 de junio). *Buenas prácticas en la escritura de código en Python*. https://openwebinars.net/blog/buenas-practicas-en-la-escritura-de-codigo-en-python/

Python Software Foundation. (s. f.). *PEP 257 – Docstring conventions*. https://peps.python.org/pep-0257/

Tokio School. (2023, 4 de agosto). *¿Qué son las buenas prácticas en Python?* https://www.tokioschool.com/noticias/buenas-practicas-python/

Xygeni. (2025, 13 de octubre). *Preguntas frecuentes sobre seguridad en Python: Todo lo que necesitas saber*. https://xygeni.io/es/blog/python-security-faqs-everything-you-need-to-know/