
<div align="center">

<table>
<tr>
<td align="center" width="50%">
<img src="imagenes/IPN-Logo-e1423337644663.jpg" width="180">
</td>
<td align="center" width="50%">

<img src="imagenes/escudo_ESCOM.png" width="180">

</td>
</tr>
</table>

# INSTITUTO POLITÉCNICO NACIONAL

## ESCUELA SUPERIOR DE CÓMPUTO

---

<img src="imagenes/senti.png" width="180">

# SENTINELS

### Proyecto de desarrollo de software

## SPRINT 1

**Materia:** INGENIERÍA DE SOFTWARE PARA SISTEMAS INTELIGENTES

### “ANALIZADOR DE CÓDIGO PYTHON ASISTIDO POR IA”

</div>

---

**Profesor:**  
Idalia Maldonado Castillo

**Equipo Sentinels:**

- Flores López Mariana - 202 Análisis y documentación
- González Hernández Diego - 202  Plataforma
- Martínez González Luis Fernando - [BOLETA_REDACTADA]  Núcleo(líder del proyecto)
- Mendoza Domínguez Jorge Samuel - 202  Plataforma(representante)
- Olivares Morales María Fernanda -[BOLETA_REDACTADA] Análisis y documentación(representante)
- Ortiz Santillan Hannia Maybelline - [BOLETA_REDACTADA] Análisis y documentación
- Santiago de Luis Mauricio - 202  Núcleo 
- Santiago Illoldi Francisco Javier - [BOLETA_REDACTADA] Análisis y documentación
- Valois Domínguez Juan José - 202   Plataforma
- Vera Martínez Sergio Alejandro - 202 Núcleo(representante)
- Toribio Segura Alma Jessica - 202  Plataforma

<div align="center">

### Grupo: 6BM2

**México, DF — 29-Sep-2026**

</div>

<div style="page-break-after: always;"></div>

## Índice de contenido

1. [Introducción](#1-introducción)
   - [1.1 Introducción](#11-introducción)
   - [1.2 Descripción general del proyecto](#12-descripción-general-del-proyecto)
   - [1.3 Objetivo general](#13-objetivo-general)
2. [Análisis](#2-análisis)
   - [2.1 Requerimientos Funcionales y No Funcionales](#21-requerimientos-funcionales-y-no-funcionales)
   - [2.2 Reglas de Negocio](#22-reglas-de-negocio)
   - [2.3 Descripción de actores](#23-descripción-de-actores)
   - [2.4 Diagrama de Casos de Uso](#24-diagrama-de-casos-de-uso)
   - [2.5 Detalle de los casos de uso](#25-detalle-de-los-casos-de-uso)
3. [Diseño](#3-diseño)
   - [3.1 Diseño de pantallas](#31-diseño-de-pantallas)
4. [Planeación](#4-planeación)
   - 4.1 a 4.10 — Planeación de actividades de Sprint 1 a 10
5. [Anexos](#5-anexos)
   - [5.1 Referencias](#51-referencias)
   - [5.2 Glosario](#52-glosario)
   - [5.3 Repositorio y tablero](#53-repositorio-y-tablero)

<div style="page-break-after: always;"></div>

## 1. Introducción

### 1.1 Introducción

Revisar código es una de las tareas más costosas del desarrollo de software. Una revisión cuidadosa encuentra nombres confusos, funciones que nadie documentó, consultas que se pueden inyectar y bucles que tardan más de lo necesario, pero exige tiempo de una persona con experiencia, y en proyectos escolares o equipos pequeños ese tiempo casi nunca existe. Las herramientas de análisis estático ayudan, aunque cada una revisa algo distinto, reporta en su propio formato y no explica por qué un hallazgo importa en el contexto de un proyecto concreto.

Los asistentes basados en modelos de lenguaje prometen cubrir ese hueco: leen el código, explican y proponen cambios. Su problema es conocido: pueden inventar un defecto que no existe o proponer un cambio que rompe el programa, y lo dicen con la misma seguridad con la que aciertan. Un desarrollador que acepta esas recomendaciones sin verificarlas cambia un problema por otro.

Sentinels propone un camino intermedio: un diagnóstico preliminar, acotado y verificable. El sistema declara de antemano qué revisa, combina reglas estáticas y herramientas conocidas con un modelo de lenguaje que explica los hallazgos a la luz del contexto del proyecto, y solo llama «validada» a una recomendación cuando la probó en un entorno aislado y el comportamiento del programa se conservó.

### 1.2 Descripción general del proyecto

Sentinels es una aplicación web que recibe un proyecto escrito en Python de tres formas: un archivo comprimido (zip), la dirección de un repositorio público de GitHub o código pegado directamente. El usuario puede acompañarlo de contexto en lenguaje natural, como las reglas de negocio, los requerimientos o la descripción de los casos de uso, y el sistema lo usa para explicar cada hallazgo en términos del proyecto.

El resultado es un reporte con hallazgos en tres ejes cerrados:

- **Buenas prácticas:** nombres según PEP 8, documentación (docstrings), formato, complejidad excesiva, código muerto o duplicado y manejo deficiente de errores.
- **Seguridad básica:** inyección de código (`eval`, `exec`, `subprocess` con entrada del usuario), inyección SQL, secretos escritos en el código y uso de funciones inseguras.
- **Optimización:** patrones ineficientes, con una propuesta de código mejorado y, cuando se puede medir, el tiempo antes y después.

Cada hallazgo indica el archivo, la línea, la regla, la severidad y qué lo produjo: una regla estática, una herramienta externa o el modelo de lenguaje. Cada propuesta de cambio se presenta como diferencia (*diff*) y se prueba en un contenedor aislado, sin red y con límites de tiempo y memoria, antes de marcarse como validada.

El sistema está dirigido a estudiantes y desarrolladores que quieren una primera revisión de su código. No es un auditor de código, no sustituye una revisión humana, no analiza otros lenguajes ni repositorios privados, y nunca modifica por su cuenta el proyecto del usuario. Lo que no está en su lista de reglas, el reporte dice explícitamente que no se evaluó.

### 1.3 Objetivo general

Desarrollar un sistema web asistido por inteligencia artificial que, dado un proyecto en Python y su contexto de negocio, identifique automáticamente un conjunto acotado y declarado de malas prácticas, vulnerabilidades básicas y oportunidades de optimización, y proponga mejoras cuya validez se verifique mediante la ejecución de pruebas en un entorno aislado.

<div style="page-break-after: always;"></div>

## 2. Análisis

### 2.1 Requerimientos Funcionales y No Funcionales

Cada requerimiento conserva su identificador durante todo el proyecto; si alguno se descarta, se marca como descartado y no se borra. La columna **Origen** indica de dónde sale: *Profesora* (lo pidió en clase), *Equipo* (decisión del equipo) o *Propuesta* (propuesta del equipo, por validar con la profesora). La **prioridad** refleja el orden en que se recortaría el alcance si faltara tiempo: los de prioridad baja son los primeros en caer.

#### 2.1.1 Requerimientos funcionales

**Cuenta y proyectos**

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-01 | El usuario puede registrarse e iniciar sesión con correo y contraseña. | Registro, inicio y cierre de sesión funcionan; un usuario no ve los proyectos de otro (prueba con dos cuentas). | Propuesta | Alta |
| RF-02 | El usuario puede crear un proyecto dando nombre y descripción. | El proyecto aparece en su lista con su fecha de creación. | Propuesta | Alta |
| RF-03 | El usuario puede cargar el código de un proyecto en un archivo zip. | Un zip dentro del tamaño máximo se acepta y se listan sus archivos `.py`; un zip con rutas `../` o con binarios se rechaza con un mensaje claro. | Profesora | Alta |
| RF-04 | El usuario puede cargar el código dando la URL de un repositorio público de GitHub. | La URL de un repositorio público se descarga y se listan sus `.py`; una URL privada o inválida devuelve un error sin detener el sistema. | Profesora | Baja |
| RF-05 | El usuario puede pegar un archivo Python directamente. | Se crea un proyecto de un solo archivo y se puede analizar. | Propuesta | Alta |
| RF-06 | El usuario puede adjuntar contexto en lenguaje natural: reglas de negocio, requerimientos o descripción de casos de uso (texto, `.md` o `.txt`). | El contexto queda ligado al proyecto y el modelo de lenguaje lo recibe al explicar cada hallazgo. | Profesora | Alta |

**Análisis: buenas prácticas** *(lista cerrada, por validar con la profesora)*

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-07 | El sistema detecta nombres que no siguen PEP 8: funciones y variables que no están en `snake_case`, clases que no están en `CapWords`, constantes que no están en `UPPER_CASE`. | En el corpus de prueba detecta al menos el 90 % de los casos sembrados y 0 falsos positivos en el archivo limpio. | Profesora | Alta |
| RF-08 | El sistema detecta funciones, clases y módulos sin docstring. | Mismo criterio de corpus que RF-07. | Profesora | Alta |
| RF-09 | El sistema detecta problemas de formato: indentación inconsistente, líneas de más de 99 caracteres, importaciones y variables sin usar. | Mismo criterio de corpus; el hallazgo indica la regla de la herramienta que lo originó. | Profesora | Alta |
| RF-10 | El sistema detecta complejidad excesiva: complejidad ciclomática mayor a 10, funciones de más de 50 líneas o anidamiento de más de 4 niveles. | Mismo criterio de corpus; el administrador puede cambiar los umbrales. | Propuesta | Media |
| RF-11 | El sistema detecta código muerto y duplicado: funciones que nunca se llaman dentro del proyecto y bloques idénticos de 6 líneas o más. | Mismo criterio de corpus. | Propuesta | Media |
| RF-12 | El sistema detecta manejo de errores deficiente: `except:` sin tipo y `except Exception: pass`. | Mismo criterio de corpus. | Propuesta | Media |

**Análisis: seguridad básica** *(lista cerrada, por validar con la profesora)*

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-13 | El sistema detecta inyección de código: `eval`, `exec`, `compile` seguido de `exec`, `os.system` y `subprocess` con `shell=True` aplicados a datos que vienen del usuario. | En el corpus detecta al menos el 90 % de los casos sembrados; distingue `eval` sobre un valor fijo (severidad baja) de `eval` sobre `input()` (severidad crítica). | Profesora | Alta |
| RF-14 | El sistema detecta inyección SQL: consultas armadas por concatenación o f-string con datos externos. | Mismo criterio de corpus que RF-13. | Propuesta | Alta |
| RF-15 | El sistema detecta secretos escritos en el código: contraseñas, tokens y llaves de API, por patrón y por entropía. | Mismo criterio de corpus; el reporte muestra el secreto enmascarado, nunca completo. | Propuesta | Alta |
| RF-16 | El sistema detecta deserialización y funciones inseguras: `pickle.load` sobre datos externos, `yaml.load` sin `Loader`, `hashlib.md5` para contraseñas y `random` para generar tokens. | Mismo criterio de corpus; el hallazgo indica la regla de la herramienta que lo originó. | Propuesta | Alta |
| RF-17 | El sistema detecta dependencias con vulnerabilidades conocidas a partir de `requirements.txt`. | Con un `requirements.txt` que fija una versión vulnerable conocida, aparece el hallazgo con su identificador (CVE o GHSA). | Propuesta | Baja |

**Análisis: optimización**

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-18 | El sistema detecta patrones ineficientes: concatenación de cadenas dentro de un bucle, `range(len(x))` para recorrer, búsquedas `in` sobre listas donde conviene un conjunto, bucles anidados sobre las mismas colecciones y `.append` en bucle donde cabe una comprensión de listas. | Mismo criterio de corpus que RF-07. | Profesora | Alta |
| RF-19 | Para cada hallazgo de optimización, el sistema propone el código optimizado como diff. | El diff se aplica sin conflictos e incluye la justificación del cambio. | Profesora | Alta |
| RF-20 | El sistema mide la mejora cuando es medible: ejecuta la versión original y la propuesta en el entorno aislado con la misma entrada y reporta los tiempos. | Para el caso del corpus reporta tiempos antes y después; si no puede ejecutar, lo indica («no medido») y nunca muestra un número inventado. | Profesora | Baja |

**Capa de inteligencia artificial y validación**

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-21 | Para cada hallazgo, el sistema genera con el modelo de lenguaje una explicación en español que cita el contexto del proyecto cuando existe. | Con un contexto de prueba que contiene una regla de negocio, la explicación la menciona cuando es relevante. | Profesora | Alta |
| RF-22 | El sistema genera pruebas unitarias (pytest) para la función afectada por una recomendación, o usa las pruebas que ya tenga el proyecto. | Las pruebas generadas se ejecutan en el entorno aislado y pasan sobre el código original en al menos un caso del corpus. | Profesora | Baja |
| RF-23 | El sistema valida una recomendación: aplica el diff en el entorno aislado, corre las pruebas y reporta «conserva el comportamiento», «rompe N pruebas» o «no se pudo validar». | En el corpus, una recomendación correcta se marca «conserva» y una recomendación saboteada a propósito se marca «rompe». | Profesora | Alta |
| RF-24 | Cada hallazgo muestra qué lo produjo (regla estática, herramienta externa o modelo de lenguaje) y su nivel de confianza. | El reporte distingue [estático] de [IA]; ningún hallazgo [IA] aparece como verificado si no pasó por RF-23. | Propuesta | Alta |

**Reporte y administración**

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RF-25 | El sistema presenta un tablero del análisis: conteo por eje y severidad, lista de hallazgos con archivo y línea, y el detalle de cada uno. | Los conteos del tablero coinciden con la lista de hallazgos. | Propuesta | Alta |
| RF-26 | El usuario puede exportar el reporte en PDF y JSON. | El PDF contiene los mismos hallazgos que la pantalla; el JSON cumple un esquema publicado. | Propuesta | Media |
| RF-27 | El sistema conserva el historial de análisis de un proyecto y muestra cómo cambió entre dos análisis. | Dos análisis del mismo proyecto muestran hallazgos nuevos, resueltos y persistentes. | Propuesta | Baja |
| RF-28 | El administrador configura cuotas y reglas activas: tamaño máximo, análisis por día, umbrales, reglas encendidas o apagadas y proveedor del modelo de lenguaje. | Cambiar un umbral cambia el resultado del siguiente análisis. | Propuesta | Media |

#### 2.1.2 Requerimientos no funcionales

| Id | Requerimiento | Criterio de aceptación | Origen | Prioridad |
|---|---|---|---|---|
| RNF-01 | **Aislamiento:** el código analizado nunca se ejecuta en el servidor del sistema; toda ejecución ocurre en un contenedor sin red, con límites de CPU, memoria y tiempo, que se destruye al terminar. | Un archivo que intenta descargar algo de internet y otro con un bucle infinito no afectan al sistema: el primero no tiene red y el segundo se detiene por tiempo. | Propuesta | Alta |
| RNF-02 | **Tiempo de respuesta:** el análisis estático de un proyecto de hasta 50 archivos o 5,000 líneas termina en menos de 60 segundos y el usuario ve el progreso. | Medido sobre un proyecto de referencia del corpus. | Propuesta | Media |
| RNF-03 | **Trazabilidad:** todo hallazgo indica archivo, línea, regla o instrumento y versión del motor. | El resultado de cada análisis cumple un esquema que exige esos campos; una prueba automática lo verifica sobre todo el corpus (0 hallazgos incompletos). | Propuesta | Alta |
| RNF-04 | **Precisión declarada:** el sistema publica, por regla, su tasa de detección y de falsos positivos sobre el corpus propio. | La tabla se genera automáticamente con las pruebas en cada versión. | Propuesta | Alta |
| RNF-05 | **Costo acotado:** el consumo del modelo de lenguaje por análisis tiene un tope configurable; al alcanzarlo, el análisis termina solo con lo estático y lo indica. | Prueba con un tope de 0 tokens: el análisis termina y lo avisa. | Equipo | Alta |
| RNF-06 | **Seguridad de la plataforma:** autenticación, autorización por usuario, secretos solo en el servidor y errores internos no expuestos al usuario. | Prueba con dos cuentas; una búsqueda de secretos en el repositorio da 0 resultados (con un caso de control que sí se detecta). | Propuesta | Alta |
| RNF-07 | **Reproducibilidad:** el sistema se levanta desde cero con los comandos del README en una máquina limpia (Windows y Linux o macOS) en menos de 15 minutos. | Lo ensaya un integrante que no lo construyó, antes de cada revisión, y anota el tiempo. | Propuesta | Alta |
| RNF-08 | **Idioma:** interfaz, mensajes y reportes en español de México. | Los textos de la interfaz viven en un archivo de cadenas; una revisión automática sobre él reporta 0 cadenas en inglés. | Propuesta | Media |
| RNF-09 | **Accesibilidad básica:** contraste AA y navegación con teclado en los flujos principales. | Lighthouse de accesibilidad de 90 o más en las 3 pantallas principales. | Propuesta | Media |
| RNF-10 | **Despliegue:** la web en Vercel, el servicio de análisis en una plataforma con contenedores y la base de datos en Supabase, en capas gratuitas o con costo aprobado por el equipo. | Direcciones públicas funcionando antes del Sprint 3. | Equipo | Alta |

### 2.2 Reglas de Negocio

| Id | Regla |
|---|---|
| RN-01 | Solo se analizan proyectos en Python. Los archivos de otros lenguajes se listan como «no analizados»; no se rechazan. |
| RN-02 | Un hallazgo tiene exactamente una severidad: crítica (seguridad explotable), alta (seguridad probable u optimización con impacto medido), media (buena práctica con costo de mantenimiento) o baja (estilo). |
| RN-03 | Una recomendación solo se muestra como «validada» si sus pruebas pasaron en el entorno aislado; si no se pudo ejecutar, se muestra como «sin validar». Ninguna recomendación se aplica automáticamente al proyecto del usuario. |
| RN-04 | Cada análisis consume una unidad de la cuota diaria del usuario; el administrador fija la cuota. |
| RN-05 | Un proyecto pertenece a un solo usuario; solo su dueño y el administrador pueden verlo. |
| RN-06 | Cada reporte declara la lista de reglas evaluadas; lo que no está en la lista no se evaluó. |
| RN-07 | El código subido se conserva solo mientras exista el proyecto; al borrar el proyecto se borran también su código y sus reportes. |
| RN-08 | El contexto en lenguaje natural es opcional; sin él, el sistema analiza igual e indica que no lo recibió. |

### 2.3 Descripción de actores

**ACT-1 · Desarrollador (usuario)**
- **Descripción:** persona que quiere una revisión preliminar de un proyecto en Python.
- **Responsabilidades:** crear su cuenta, registrar proyectos, cargar código y contexto, lanzar análisis, revisar hallazgos, aceptar o descartar recomendaciones y exportar el reporte.
- **Interacción con el sistema:** por la aplicación web, con correo y contraseña. Solo ve sus propios proyectos (RN-05).

**ACT-2 · Administrador**
- **Descripción:** persona del equipo que opera el sistema.
- **Responsabilidades:** gestionar usuarios; fijar cuotas (tamaño de proyecto, análisis por día); encender o apagar reglas y ajustar umbrales; elegir el proveedor del modelo de lenguaje y su tope de consumo.
- **Interacción con el sistema:** por una sección de administración de la aplicación web. Sus cambios afectan a los análisis que se lancen después.

**ACT-3 · Motor de análisis** *(actor de sistema)*
- **Descripción:** servicio interno que realiza el análisis. Se modela como actor porque trabaja de forma asíncrona, después de que el usuario lanza un análisis.
- **Responsabilidades:** aplicar las reglas estáticas y las herramientas externas, pedir explicaciones y propuestas al modelo de lenguaje, y enviar al entorno aislado todo lo que deba ejecutarse.
- **Interacción con el sistema:** recibe análisis pendientes y devuelve hallazgos y recomendaciones; nunca ejecuta código del usuario fuera del entorno aislado (RNF-01).

**ACT-4 · Proveedor del modelo de lenguaje** *(actor externo)*
- **Descripción:** servicio externo de modelo de lenguaje; el proveedor lo elige el equipo.
- **Responsabilidades:** redactar explicaciones, proponer cambios de código y generar pruebas.
- **Interacción con el sistema:** el motor le envía el código como dato, junto con el contexto del proyecto, y respeta el tope de consumo (RNF-05). Lo que devuelve se trata como sugerencia, nunca como hecho verificado (RF-24).

**ACT-5 · GitHub** *(actor externo)*
- **Descripción:** plataforma de donde se puede obtener el código de un repositorio público.
- **Responsabilidades:** entregar el contenido del repositorio cuando el usuario da su dirección.
- **Interacción con el sistema:** el sistema solo lee repositorios públicos (RF-04); no publica cambios ni abre solicitudes en ellos.

**ACT-6 · Revisor o profesora**
- **Descripción:** persona que consulta los resultados sin lanzar análisis nuevos.
- **Responsabilidades:** revisar reportes e historial y verificar que lo reportado corresponde a lo que el sistema hace.
- **Interacción con el sistema:** acceso de solo lectura a los reportes que se le compartan.

### 2.4 Diagrama de Casos de Uso

> Se entrega en el Sprint 2, como indica la estructura publicada para el documento.

### 2.5 Detalle de los casos de uso

> Se entrega en el Sprint 2, junto con el diagrama.

<div style="page-break-after: always;"></div>

## 3. Diseño

### 3.1 Diseño de pantallas

> Sin propuesta de pantallas en este sprint.

<div style="page-break-after: always;"></div>

## 4. Planeación

El proyecto se organiza en 10 sprints semanales, de martes a martes, más una semana de pruebas con la profesora. Cada sprint cierra con la revisión en clase. El equipo tiene tres subequipos, cada uno con un representante:

- **Núcleo** (motor de análisis, IA, datos e infraestructura): Luis Fernando Martínez González (líder del proyecto), Sergio Alejandro Vera Martínez (representante) y Mauricio Santiago de Luis.
- **Plataforma** (aplicación web, API y despliegue): Jorge Samuel Mendoza Domínguez (representante), Alma Jessica Toribio Segura, Juan José Valois Domínguez y Diego González Hernández.
- **Análisis y documentación** (requerimientos, casos de uso, pantallas, documento del sprint y pruebas de aceptación): María Fernanda Olivares Morales (representante), Francisco Javier Santiago Illoldi, Mariana Flores López y Hannia Maybelline Ortiz Santillan.

| Sprint | Fechas | Tema |
|---|---|---|
| 1 | 22 sep – 29 sep | Organización, requerimientos, actores, planeación global y repositorio |
| 2 | 29 sep – 6 oct | Casos de uso, diseño de pantallas, arquitectura y esqueleto desplegado |
| 3 | 6 oct – 13 oct | Carga de proyectos (zip, GitHub, código pegado) y cuentas |
| 4 | 13 oct – 20 oct | Motor de buenas prácticas y corpus de prueba |
| 5 | 20 oct – 27 oct | Motor de seguridad básica |
| 6 | 27 oct – 3 nov | Capa de IA: explicaciones con el contexto del proyecto |
| 7 | 3 nov – 10 nov | Optimización: detección, propuesta y medición en el entorno aislado |
| 8 | 10 nov – 17 nov | Validación de recomendaciones con pruebas |
| 9 | 17 nov – 24 nov | Tablero, exportación, historial y administración |
| 10 | 24 nov – 1 dic | Estabilización y entrega de la funcionalidad completa |
| Pruebas | 1 dic – 8 dic | Pruebas con la profesora, correcciones y presentación final |

En los sprints futuros, cada actividad tiene como responsable a un subequipo; la persona se asigna al planear ese sprint y el porcentaje de cumplimiento se registra al cerrarlo.

### 4.1 Planeación de actividades de Sprint 1

*22 al 29 de septiembre. Objetivo: organizarse, definir qué se va a construir y dejar listo el repositorio.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP1-A01 | Planeación global de los 10 sprints y del Sprint 1 con actividades por persona | Luis Fernando Martínez González | por medir |
| SP1-A02 | Repositorio: creación, ramas, convenciones de documentación, colaboradores | Luis Fernando Martínez González | por medir |
| SP1-A03 | Registro de decisión de arquitectura: stack y lenguaje analizado | Luis Fernando Martínez González | por medir |
| SP1-A04 | Integrar, revisar y entregar el documento del Sprint 1 | Luis Fernando Martínez González | por medir |
| SP1-A05 | Comparativa de herramientas de análisis estático para Python | Sergio Alejandro Vera Martínez | por medir |
| SP1-A06 | Corpus inicial de prueba: 5 archivos con defectos sembrados y 1 limpio | Sergio Alejandro Vera Martínez | por medir |
| SP1-A07 | Investigación del entorno aislado de ejecución (sandbox) con recomendación | Mauricio Santiago de Luis | por medir |
| SP1-A08 | Comparativa de proveedores de modelos de lenguaje: costo, límites, capa gratuita | Mauricio Santiago de Luis | por medir |
| SP1-A09 | Esqueleto de la aplicación web (Next.js + TypeScript + Tailwind) | Jorge Samuel Mendoza Domínguez | por medir |
| SP1-A10 | Convenciones de trabajo del repositorio: ramas, commits, solicitudes de integración | Jorge Samuel Mendoza Domínguez | por medir |
| SP1-A11 | Borrador del contrato de la API (OpenAPI v0) | Alma Jessica Toribio Segura | por medir |
| SP1-A12 | Revisión de los requerimientos funcionales desde el backend: viabilidad y dudas | Alma Jessica Toribio Segura | por medir |
| SP1-A13 | Investigación de plataformas de despliegue (web, API con contenedores, base de datos) | Juan José Valois Domínguez | por medir |
| SP1-A14 | Creación de las cuentas base del proyecto (Supabase de pruebas, Vercel) | Juan José Valois Domínguez | por medir |
| SP1-A15 | Wireframes de baja fidelidad de 3 pantallas | Diego González Hernández | por medir |
| SP1-A16 | Tablero de gestión con las actividades del sprint y sus responsables | Diego González Hernández | por medir |
| SP1-A17 | Redacción de introducción, descripción general, objetivo general y glosario | María Fernanda Olivares Morales | por medir |
| SP1-A18 | Revisión de requerimientos funcionales y no funcionales: criterios medibles, sin duplicados | Francisco Javier Santiago Illoldi | por medir |
| SP1-A19 | Redacción de reglas de negocio y descripción de actores | Mariana Flores López | por medir |
| SP1-A20 | Marco de referencia: buenas prácticas y seguridad básica en Python (APA 7) | Hannia Maybelline Ortiz Santillan | por medir |
| SP1-A21 | Portada, índice y formato del documento | Hannia Maybelline Ortiz Santillan | por medir |
| SP1-A22 | Aceptar la invitación al repositorio, primer commit propio, encuestas del equipo y reporte individual | Los 11 integrantes | por medir |
| SP1-A23 | Revisión de coherencia y estilo único del borrador del documento | María Fernanda Olivares Morales | por medir |
| SP1-A24 | Matriz de trazabilidad requerimiento–actor–sprint | Francisco Javier Santiago Illoldi | por medir |
| SP1-A25 | Pruebas de aceptación v0 para RF-01 a RF-16 | Mariana Flores López | por medir |

### 4.2 Planeación de actividades de Sprint 2

*29 de septiembre al 6 de octubre. Objetivo: casos de uso, diseño de pantallas, arquitectura y primera versión desplegada.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP2-A01 | Diagrama de casos de uso y detalle de cada caso | Análisis y documentación | 0 % (planeado) |
| SP2-A02 | Mockups de media fidelidad de las pantallas principales | Análisis y documentación | 0 % (planeado) |
| SP2-A03 | Registros de decisión: despliegue de la API y entorno aislado de ejecución | Núcleo | 0 % (planeado) |
| SP2-A04 | Servicio de análisis con punto de salud y aplicación web desplegados | Plataforma | 0 % (planeado) |
| SP2-A05 | Base de datos de pruebas con autenticación de usuarios | Plataforma | 0 % (planeado) |
| SP2-A06 | Lista cerrada de reglas ratificada con la profesora | Luis Fernando Martínez González | 0 % (planeado) |

### 4.3 Planeación de actividades de Sprint 3

*6 al 13 de octubre. Objetivo: carga de proyectos y cuentas.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP3-A01 | Crear proyecto y cargarlo por zip con validaciones (tamaño, rutas, extensiones) | Plataforma | 0 % (planeado) |
| SP3-A02 | Carga por URL de repositorio público de GitHub | Plataforma | 0 % (planeado) |
| SP3-A03 | Carga de código pegado y del contexto en lenguaje natural | Plataforma | 0 % (planeado) |
| SP3-A04 | Validación de archivos de entrada y rechazo de zips maliciosos | Núcleo | 0 % (planeado) |
| SP3-A05 | Pruebas de aceptación de RF-02 a RF-06 | Análisis y documentación | 0 % (planeado) |

### 4.4 Planeación de actividades de Sprint 4

*13 al 20 de octubre. Objetivo: motor de buenas prácticas.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP4-A01 | Reglas de buenas prácticas RF-07 a RF-12 sobre el árbol sintáctico y herramientas externas | Núcleo | 0 % (planeado) |
| SP4-A02 | Corpus de prueba etiquetado v1 con tasa de detección por regla | Núcleo | 0 % (planeado) |
| SP4-A03 | Formato único de hallazgo | Núcleo | 0 % (planeado) |
| SP4-A04 | Tablero básico de hallazgos en la aplicación web | Plataforma | 0 % (planeado) |
| SP4-A05 | Pruebas de aceptación del motor de buenas prácticas | Análisis y documentación | 0 % (planeado) |

### 4.5 Planeación de actividades de Sprint 5

*20 al 27 de octubre. Objetivo: motor de seguridad básica.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP5-A01 | Reglas de seguridad RF-13 a RF-16 | Núcleo | 0 % (planeado) |
| SP5-A02 | Enmascarado de secretos en el reporte | Núcleo | 0 % (planeado) |
| SP5-A03 | Detección de dependencias vulnerables (RF-17), si cabe en el sprint | Núcleo | 0 % (planeado) |
| SP5-A04 | Casos de prueba de seguridad, incluido un archivo que intenta manipular al modelo de lenguaje | Análisis y documentación | 0 % (planeado) |
| SP5-A05 | Vista de hallazgos de seguridad en la aplicación web | Plataforma | 0 % (planeado) |

### 4.6 Planeación de actividades de Sprint 6

*27 de octubre al 3 de noviembre. Objetivo: capa de inteligencia artificial.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP6-A01 | Capa de abstracción del proveedor del modelo de lenguaje con tope de consumo | Núcleo | 0 % (planeado) |
| SP6-A02 | Explicación de cada hallazgo con el contexto del proyecto (RF-21) | Núcleo | 0 % (planeado) |
| SP6-A03 | Etiqueta del instrumento que produjo cada hallazgo (RF-24) | Núcleo | 0 % (planeado) |
| SP6-A04 | Pantalla de detalle del hallazgo con su explicación | Plataforma | 0 % (planeado) |
| SP6-A05 | Pruebas de aceptación con y sin contexto de negocio | Análisis y documentación | 0 % (planeado) |

### 4.7 Planeación de actividades de Sprint 7

*3 al 10 de noviembre. Objetivo: optimización y entorno aislado operativo.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP7-A01 | Detección de patrones ineficientes (RF-18) | Núcleo | 0 % (planeado) |
| SP7-A02 | Propuesta de código optimizado como diff (RF-19) | Núcleo | 0 % (planeado) |
| SP7-A03 | Entorno aislado operativo y medición de tiempos (RNF-01, RF-20) | Núcleo | 0 % (planeado) |
| SP7-A04 | Vista del diff propuesto en la aplicación web | Plataforma | 0 % (planeado) |
| SP7-A05 | Casos de prueba del entorno aislado (bucle infinito, acceso a red) | Análisis y documentación | 0 % (planeado) |

### 4.8 Planeación de actividades de Sprint 8

*10 al 17 de noviembre. Objetivo: validación de recomendaciones.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP8-A01 | Validación de recomendaciones con las pruebas del proyecto (RF-23) | Núcleo | 0 % (planeado) |
| SP8-A02 | Generación de pruebas con el modelo de lenguaje (RF-22), si cabe en el sprint | Núcleo | 0 % (planeado) |
| SP8-A03 | Vista del resultado de la validación en la aplicación web | Plataforma | 0 % (planeado) |
| SP8-A04 | Pruebas de aceptación con una recomendación correcta y una saboteada | Análisis y documentación | 0 % (planeado) |

### 4.9 Planeación de actividades de Sprint 9

*17 al 24 de noviembre. Objetivo: tablero completo, exportación, historial y administración.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP9-A01 | Tablero completo del análisis (RF-25) | Plataforma | 0 % (planeado) |
| SP9-A02 | Exportación del reporte en PDF y JSON (RF-26) | Plataforma | 0 % (planeado) |
| SP9-A03 | Historial y comparación de análisis (RF-27) | Núcleo | 0 % (planeado) |
| SP9-A04 | Administración de cuotas y reglas (RF-28) | Plataforma | 0 % (planeado) |
| SP9-A05 | Revisión de accesibilidad y manual de usuario | Análisis y documentación | 0 % (planeado) |

### 4.10 Planeación de actividades de Sprint 10

*24 de noviembre al 1 de diciembre. Objetivo: estabilización y entrega de la funcionalidad completa.*

| Id | Actividad | Responsable | % de cumplimiento |
|---|---|---|---|
| SP10-A01 | Corrección de todos los defectos graves abiertos | Núcleo y Plataforma | 0 % (planeado) |
| SP10-A02 | Instalación desde cero con el README en una máquina ajena (RNF-07) | Plataforma | 0 % (planeado) |
| SP10-A03 | Tabla de precisión por regla publicada (RNF-04) | Núcleo | 0 % (planeado) |
| SP10-A04 | Documento final del proyecto | Análisis y documentación | 0 % (planeado) |
| SP10-A05 | Ensayo del recorrido completo para la presentación | Los tres subequipos | 0 % (planeado) |

<div style="page-break-after: always;"></div>

## 5. Anexos

### 5.1 Referencias

- Python Software Foundation. (2001). *PEP 8 – Style Guide for Python Code*. https://peps.python.org/pep-0008/
- Python Software Foundation. (2001). *PEP 257 – Docstring Conventions*. https://peps.python.org/pep-0257/
- OWASP Foundation. (2021). *OWASP Top 10: 2021*. https://owasp.org/Top10/
- MITRE. (s. f.). *CWE-78: Improper Neutralization of Special Elements used in an OS Command*. https://cwe.mitre.org/data/definitions/78.html
- MITRE. (s. f.). *CWE-89: Improper Neutralization of Special Elements used in an SQL Command*. https://cwe.mitre.org/data/definitions/89.html
- MITRE. (s. f.). *CWE-94: Improper Control of Generation of Code*. https://cwe.mitre.org/data/definitions/94.html
- MITRE. (s. f.). *CWE-798: Use of Hard-coded Credentials*. https://cwe.mitre.org/data/definitions/798.html

### 5.2 Glosario

| Término | Significado |
|---|---|
| Hallazgo | Resultado de aplicar una regla: archivo, línea, regla, instrumento, severidad y mensaje. |
| Regla | Comprobación concreta y declarada dentro de un eje. Lo que no está en la lista de reglas no se evalúa. |
| Instrumento | Lo que produjo el hallazgo: una regla estática, una herramienta externa o el modelo de lenguaje. |
| Recomendación validada | Cambio propuesto que se probó en el entorno aislado sin romper las pruebas. |
| Entorno aislado (sandbox) | Contenedor desechable, sin red y con límites de tiempo y memoria, donde se ejecuta el código analizado. |
| Corpus | Colección propia de archivos Python con defectos sembrados y archivos limpios, que sirve para medir la detección y los falsos positivos de cada regla. |

### 5.3 Repositorio y tablero

- **Repositorio del proyecto** (privado): https://github.com/luisfernandomtzg/sentinels
- **Tablero de gestión:** se agrega cuando el equipo elija la herramienta.