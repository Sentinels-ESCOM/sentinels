# CU-03 · Cargar código (zip, GitHub, pegado) — ficha v2

**Autor del caso de uso:** Juan José Valois Domínguez
**Objetivo:** Permitir que el desarrollador ingrese el código Python de su proyecto a Sentinels por cualquiera de las tres vías soportadas (archivo zip, URL de un repositorio público de GitHub o código pegado), validando la entrada de forma segura antes de guardarla, para que después pueda lanzar un análisis (CU-05).

**Actividad:** SP3-A21 · **Fecha:** 10-10-2026

## Ficha

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador (ACT-1), actor principal. GitHub (ACT-5), actor externo de apoyo: solo participa en la carga por URL de repositorio público. |
| **Precondiciones** | 1. El desarrollador tiene una sesión activa (CU-01). 2. Existe un proyecto propio donde cargar el código; si no existe, lo crea primero con «Nuevo proyecto» (RF-02, CU-02). 3. El proyecto pertenece al desarrollador y solo él puede verlo y modificarlo (RN-05). |
| **Flujos alternos** | **[A1] Carga por URL de GitHub (RF-04):** en la pestaña «GitHub Repo» el desarrollador pega `https://github.com/<dueño>/<repo>`. El sistema descarga el zip de la rama principal por la API pública de GitHub (tope de 5 MB y 15 segundos, sin `git clone` y sin ejecutar nada) y lo pasa por la misma validación que el zip. **[A2] Carga de código pegado (RF-05):** en la pestaña «Pegar Código» el desarrollador pega un archivo Python; el sistema crea un archivo `.py` en el proyecto con su conteo de líneas. **[A3] Zip con archivos de texto que no son Python (RN-01):** esos archivos se listan como «no analizado» y el zip se acepta igual. |
| **Excepciones** | **[E1] Entrada no válida (zip o GitHub):** la API responde 422 y la pantalla muestra el motivo en español que devuelve la API; no se guarda nada. Ejemplos exactos: *«El ZIP contiene rutas absolutas o relativas peligrosas (Zip Slip).»*, *«El ZIP contiene enlaces simbólicos.»*, *«Se ha detectado contenido binario no permitido.»*, *«Demasiados archivos en el ZIP.»*, *«El ZIP contiene archivos con una compresión sospechosamente alta (Zip bomba).»*. **[E2] URL de GitHub inválida:** 422, *«La URL debe tener la forma https://github.com/<dueño>/<repo>.»*. **[E3] Repositorio inexistente o privado:** 422, *«El repositorio no existe o no es público.»*. **[E4] GitHub no responde en 15 s:** 503, *«GitHub no respondió en 15 segundos.»*; el resto del sistema sigue funcionando (RNF-12). **[E5] Supabase no responde al guardar:** 503, *«El servicio externo no respondió; lo demás sigue funcionando.»* (RNF-12). **[E6] Sin sesión o sesión inválida:** 401, *«Inicia sesión para continuar.»*; la aplicación manda al desarrollador a «Entrar». |
| **Postcondición** | Los archivos aceptados quedan guardados y ligados al proyecto, con su ruta, número de líneas y contenido como texto; los `.py` quedan con `analizable: true` y los demás archivos de texto como «no analizado» (RN-01). La lista que ve el desarrollador coincide con la guardada. Si la entrada se rechazó, el proyecto queda sin cambios. El análisis no se lanza aquí: eso es CU-05. |
| **RF/RN que cubre** | RF-02, RF-03, RF-04, RF-05 · RN-01, RN-05 · RNF-12 |
| **Pantalla o mockup** | Pantalla 1: Lista de proyectos y Pantalla 2: Subir código y contexto (mockups de media fidelidad de Maybe, Sprint 2), con las pestañas «Archivo ZIP» (RF-03), «GitHub Repo» (RF-04) y «Pegar Código» (RF-05). |

## Flujo principal

1. El Desarrollador abre la **Pantalla 1: Lista de proyectos** y elige un proyecto propio; si aún no tiene uno, pulsa «Nuevo proyecto», escribe nombre y descripción, y el sistema lo crea (RF-02).
2. El sistema muestra la **Pantalla 2: Subir código y contexto** del proyecto, con las pestañas «Archivo ZIP», «GitHub Repo» y «Pegar Código».
3. El Desarrollador elige una pestaña de la **Pantalla 2: Subir código y contexto** y entrega el código: arrastra su `.zip`, escribe la URL del repositorio público o pega el código Python.
4. El sistema valida la entrada sin extraer nada al disco ni ejecutar código: aplica la validación de zip en memoria (la misma para el zip subido y el descargado de GitHub) y comprueba que el código pegado no esté vacío ni pase de 200 KB.
5. El sistema guarda los archivos aceptados ligados al proyecto y responde con la lista de archivos con su ruta, número de líneas y si es analizable.
6. La **Pantalla 2: Subir código y contexto** muestra la lista de archivos cargados con su conteo de líneas, marca como «no analizado» los que no son `.py` (RN-01) y deja el proyecto listo para el análisis (CU-05).