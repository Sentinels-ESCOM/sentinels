# CU-03 · Cargar código (zip, GitHub, pegado) — ficha v2

**Autor del caso de uso:** Juan José Valois Domínguez
**Actividad:** SP3-A21 · **Fecha:** 09-10-2026
**Objetivo del caso de uso:** Permitir que el desarrollador ingrese el código Python de su proyecto a la plataforma Sentinels por cualquiera de las tres vías soportadas —archivo zip, URL de un repositorio público de GitHub o código pegado directamente—, validando la entrada de forma segura antes de guardarla, para que posteriormente pueda lanzar un análisis (CU-05).

## Ficha

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador (ACT-1), actor principal. GitHub (ACT-5), actor externo de apoyo: solo participa en el camino por URL de repositorio público (relación «includes» del diagrama de casos de uso). |
| **Precondiciones** | 1. El desarrollador tiene una sesión activa (CU-01). 2. Existe un proyecto propio del desarrollador donde cargar el código (RN-05: un proyecto pertenece a un solo usuario y solo su dueño puede verlo y modificarlo); si no existe, lo crea primero con «Nuevo proyecto» (RF-02). |
| **Disparador** | El desarrollador pulsa el botón «Analizar» de un proyecto en la Pantalla 1: Lista de proyectos (o «Nuevo proyecto» seguido de «Analizar»). |
| **Flujos alternos** | **[A1] Carga por URL de GitHub (RF-04):** en la pestaña «GitHub Repo» el desarrollador pega `https://github.com/<dueño>/<repo>`; el sistema consulta la API pública de GitHub, descarga el zip de la rama principal (tope de 5 MB y 15 segundos) y lo pasa por la misma validación del zip ([A04] `validar_zip`). No usa `git clone` ni ejecuta nada. **[A2] Zip con archivos no Python (RN-01):** si el zip contiene archivos de texto que no son `.py`, se listan como «no analizado» y el zip se acepta igual; no se rechazan. **[A3] Código pegado (RF-05):** en la pestaña «Pegar Código» el desarrollador pega un archivo Python; el sistema crea un proyecto de un solo archivo `.py` con su conteo de líneas. |
| **Excepciones** | **[E1] Entrada no válida (zip o GitHub):** ruta insegura (`../` o absoluta), enlace simbólico, binario, zip mayor a 5 MB, más de 200 archivos, más de 20 MB descomprimido o compresión mayor a 100 : 1. La API responde 422 y el sistema muestra el motivo en español que devuelve la API, por ejemplo: *«Invalido»* **[E2] URL de GitHub inválida, privada o inexistente:** la API responde 422 con el mensaje *«Invalido»*. El sistema no se detiene. **[E3] GitHub no responde:** si la descarga tarda más de 15 s, la API responde 503 y el sistema muestra: *«Servicioexterno»* (RNF-12). **[E4] Código pegado vacío o mayor a 200 KB:** la API responde 422 mostrando el motivo en español. **[E5]Invalido** la API responde 401 y la aplicación lo manda a «Entrar». **[E6] Proyecto inexistente o de otro usuario:** la API responde 404 y el sistema muestra: *«Noencontrado»* |
| **Postcondición** | Los archivos `.py` aceptados quedan guardados ligados al proyecto (ruta, número de líneas y contenido como texto, marcados `analizable: true`); los archivos de texto no Python quedan listados como «no analizado» (RN-01). La lista mostrada en pantalla coincide con la guardada. Si la entrada se rechazó, el proyecto queda sin cambios. El análisis aún no se lanza: eso es CU-05. |
| **RF/RN que cubre** | RF-02, RF-03, RF-04, RF-05 · RN-01, RN-05 · RNF-12 |
| **Pantalla o mockup** | Pantalla 1: Lista de proyectos (documento del Sprint 2, figura 1) y Pantalla 2: Subir código y contexto (documento del Sprint 2, figura 2; mockup de media fidelidad de Hannia, Sprint 2), con las pestañas «Archivo ZIP» (RF-03), «GitHub Repo» (RF-04) y «Pegar Código» (RF-05). |

### Flujo Principal

1. El Desarrollador pulsa «Analizar» en la tarjeta de un proyecto de la **Pantalla 1: Lista de proyectos** (si aún no tiene proyecto, pulsa «Nuevo proyecto», da nombre y descripción, y el sistema lo crea — RF-02).
2. El sistema muestra la **Pantalla 2: Subir código y contexto** con las tres pestañas de origen del código: «Archivo ZIP», «GitHub Repo» y «Pegar Código».
3. El Desarrollador elige una pestaña y proporciona el código: arrastra su archivo `.zip` a la zona de carga, escribe la URL `https://github.com/<dueño>/<repo>`, o pega el código Python directamente.
4. El sistema valida la entrada sin extraer nada al disco ni ejecutar código: aplica `validar_zip` en memoria al zip (el subido o el descargado de GitHub, mismos límites en ambos caminos) y verifica que el pegado no esté vacío ni supere 200 KB.
5. El sistema guarda los archivos `.py` aceptados ligados al proyecto y responde la lista con `{ruta, lineas, analizable}`.
6. El sistema muestra en pantalla la lista de archivos cargados con su conteo de líneas, lista los archivos de texto no Python como «no analizado» (RN-01) y habilita al Desarrollador continuar al análisis (CU-05).

---

## Qué implementa el Sprint 3

El tercer camino de este caso de uso, **la carga por URL de repositorio público de GitHub (RF-04)**, que es lo que programo esta semana: la ruta `POST /proyectos/{id}/github` (rama `feat/plataforma/carga-github`, entregada en `docs/insumos/sprint-03/valois-carga-github.md`, actividad SP3-A02). Valida la URL con expresión regular, consulta la API pública de GitHub, descarga el zipball con timeout de 15 s y tope de 5 MB, lo pasa por `validar_zip` de Mauricio (A04) y guarda lo aceptado con la misma forma que el zip de Jessica (A01). Los caminos zip y pegado los implementa Jessica esta misma semana (A01 y A03), así que el flujo completo del caso de uso queda cubierto entre los dos.

**Qué queda para después:** repositorios privados y ramas distintas a la principal (fuera del alcance de A02); el lanzamiento del análisis (CU-05) y la adjunción de contexto (CU-04), que tienen sus propias fichas.

## Cambios respecto a la v1

1. **El límite de tamaño del zip bajó de 10 MB a 5 MB.** El wireframe del Sprint 2 (figura 2 del documento) anunciaba «Límite 10MB», pero los límites reales quedaron fijos por decisión de arquitectura en ADR-0006 (A04): 5 MB comprimido, 200 archivos, 20 MB descomprimido y compresión máxima de 100 : 1. La ficha se actualiza para que coincida con lo que se programa.
2. **Se unificaron los mensajes de error con el contrato de la API v0.2 (sección 7 de la guía del Sprint 3).** Antes la ficha no fijaba textos; ahora cada excepción cita el mensaje exacto que ve el usuario (cuerpo `{"detail": "texto en español"}`), incluidos los textos 404 y 503 del contrato.
3. **El camino de GitHub quedó acotado a repositorios públicos y a la rama principal**, con los tiempos de espera (15 s) y el tope de descarga (5 MB) que antes no estaban especificados.


