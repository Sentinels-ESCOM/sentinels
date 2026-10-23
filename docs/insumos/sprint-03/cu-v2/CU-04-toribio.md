# CU-04 · Adjuntar contexto en lenguaje natural (ficha v2)

**Autor del caso de uso:** Alma Jessica Toribio Segura · **Actividad:** SP4-A18 · **Fecha:** 18-10-2026
**Objetivo del caso de uso:** Permitir al desarrollador escribir o subir, en lenguaje natural, cómo funciona su sistema (reglas de negocio, requerimientos, casos de uso) y guardarlo en su proyecto para que después se procese con IA. El contexto es opcional: sin él, el proyecto funciona igual.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | El desarrollador inició sesión y tiene un proyecto propio creado. |
| **Flujos alternos** | **[A1] Subir un archivo en lugar de escribir:** en la **Página del proyecto** el desarrollador elige un archivo `.md` o `.txt`; la pantalla lee su texto en el navegador y lo coloca en el cuadro de contexto; el flujo sigue en el paso 5. <br>**[A2] Editar un contexto ya guardado:** la **Página del proyecto** muestra el cuadro con el texto guardado y su fecha de última actualización; el desarrollador lo modifica y guarda, y el nuevo texto reemplaza al anterior. <br>**[A3] No adjuntar contexto:** el desarrollador no escribe nada y continúa con la carga de código y el análisis desde la **Página del proyecto**; el proyecto funciona igual. |
| **Excepciones** | **[E1] Contexto demasiado largo:** el texto pasa de 20 000 caracteres. No se guarda y la **Página del proyecto** muestra: *«El contexto supera los 20 000 caracteres.»* (`api/app/rutas/contexto.py`, línea 39) <br>**[E2] Caracteres no permitidos:** el texto trae bytes nulos (por ejemplo, de un archivo dañado). No se guarda y la pantalla muestra: *«El contexto contiene caracteres no permitidos.»* (`api/app/rutas/contexto.py`, línea 41) <br>**[E3] Sesión vencida o ausente:** la pantalla muestra: *«Inicia sesión para continuar.»* (`api/app/auth.py`, línea 13) <br>**[E4] Proyecto ajeno o inexistente:** la pantalla muestra: *«Proyecto no encontrado.»* (`api/app/deps.py`, línea 18) <br>**[E5] La base de datos no responde:** la pantalla muestra: *«El servicio externo no respondió; lo demás sigue funcionando.»* (`api/app/auth.py`, línea 14) <br>En todos los casos el contexto guardado antes no se modifica. <br>**Fuente de los mensajes:** `api/app/rutas/contexto.py` (E1 y E2); los de sesión y proyecto (E3 a E5) los devuelven `api/app/auth.py` y `api/app/deps.py`, que esa ruta usa. |
| **Postcondición** | El contexto queda guardado en el proyecto, visible solo para su dueño, con su fecha de actualización y listo para procesarse con IA (CU-12). Si ocurre una excepción, el proyecto conserva el contexto que tenía. |
| **RF/RN que cubre** | RF-06; RN-05 (cada usuario ve solo lo suyo), RN-07 (borrar un proyecto borra su contexto), RN-08 (el contexto es opcional). |
| **Pantalla o mockup** | Pantalla 2 «Subir código y contexto» (`docs/insumos/sprint-02/ortiz-mockups/pantalla2-subir-codigo.png`) y la **Página del proyecto** `/proyectos/[id]`. |

### Flujo Principal
1. En la **Pantalla de inicio de sesión** el desarrollador entra con su cuenta.
2. El sistema lo lleva a la **Lista de proyectos** (`/proyectos`), donde elige uno de sus proyectos.
3. El sistema abre la **Página del proyecto** (`/proyectos/[id]`), consulta el contexto guardado y lo muestra en el cuadro de contexto; si el proyecto no tiene contexto, el cuadro aparece vacío.
4. En la **Página del proyecto**, el desarrollador escribe en el cuadro, con sus propias palabras, cómo funciona su sistema (por ejemplo, «Los pedidos de más de 500 pesos llevan envío gratis»).
5. El desarrollador pulsa «Guardar» en la **Página del proyecto**.
6. El sistema comprueba que el texto no pase de 20 000 caracteres ni traiga caracteres no permitidos, y lo guarda como el contexto del proyecto, reemplazando el anterior si lo había.
7. La **Página del proyecto** muestra el contexto guardado con su fecha de última actualización, y el desarrollador puede continuar con la carga de código o con el análisis.
