# CU-04 · Adjuntar contexto en lenguaje natural (ficha v2)

**Autor del caso de uso:** Alma Jessica Toribio Segura · **Actividad:** SP3-A22 · **Fecha:** 11-10-2026
**Objetivo del caso de uso:** Permitir al desarrollador escribir o subir, en lenguaje natural, cómo funciona su sistema (reglas de negocio, requerimientos, casos de uso) y guardarlo en su proyecto para que después se procese con IA. El contexto es opcional: sin él, el proyecto funciona igual.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | El desarrollador inició sesión y tiene un proyecto propio creado. |
| **Disparador** | El desarrollador abre la página de uno de sus proyectos. |
| **Flujos alternos** | **[A1] Subir un archivo en lugar de escribir:** el desarrollador elige un archivo `.md` o `.txt`; la pantalla lee su texto en el navegador y lo coloca en el cuadro de contexto; el flujo sigue en el paso 4. <br>**[A2] Editar un contexto ya guardado:** el cuadro aparece con el texto guardado y su fecha de última actualización; el desarrollador lo modifica y guarda, y el nuevo texto reemplaza al anterior. <br>**[A3] No adjuntar contexto:** el desarrollador no escribe nada y continúa con la carga de código y el análisis; el proyecto funciona igual. |
| **Excepciones** | **[E1] Contexto demasiado largo:** el texto pasa de 20 000 caracteres. No se guarda y el sistema muestra: *«El contexto supera los 20 000 caracteres.»* <br>**[E2] Caracteres no permitidos:** el texto trae bytes nulos (por ejemplo, de un archivo dañado). No se guarda y el sistema muestra: *«El contexto contiene caracteres no permitidos.»* <br>**[E3] Sesión vencida o ausente:** el sistema muestra: *«Inicia sesión para continuar.»* <br>**[E4] Proyecto ajeno o inexistente:** el sistema muestra: *«Proyecto no encontrado.»* <br>**[E5] La base de datos no responde:** el sistema muestra: *«El servicio externo no respondió; lo demás sigue funcionando.»* En todos los casos el contexto guardado antes no se modifica. |
| **Postcondición** | El contexto queda guardado en el proyecto, visible solo para su dueño, con su fecha de actualización y listo para procesarse con IA (CU-12). Si ocurre una excepción, el proyecto conserva el contexto que tenía. |
| **RF/RN que cubre** | RF-06; RN-05 (cada usuario ve solo lo suyo), RN-07 (borrar un proyecto borra su contexto), RN-08 (el contexto es opcional). |
| **Pantalla o mockup** | Pantalla 2 «Subir código y contexto» (`docs/insumos/sprint-02/ortiz-mockups/pantalla2-subir-codigo.png`) y la página del proyecto `/proyectos/[id]` (A16). |

### Flujo Principal
1. El desarrollador inicia sesión y abre uno de sus proyectos desde la **lista de proyectos**.
2. El sistema consulta el contexto del proyecto y muestra la **página del proyecto** con la tabla de archivos y el cuadro de contexto; si el proyecto no tiene contexto, el cuadro aparece vacío.
3. El desarrollador escribe en el cuadro, con sus propias palabras, cómo funciona su sistema (por ejemplo, «Los pedidos de más de 500 pesos llevan envío gratis»).
4. El desarrollador pulsa «Guardar».
5. El sistema comprueba que el texto no pase de 20 000 caracteres ni traiga caracteres no permitidos, y lo guarda como el contexto del proyecto, reemplazando el anterior si lo había.
6. El sistema muestra el contexto guardado con su fecha de última actualización, y el desarrollador puede continuar con la carga de código o con el análisis.

## Qué implementa el Sprint 3
- **API (A03.2):** tabla `contextos` con RLS por dueño, `PUT /proyectos/{id}/contexto` (hasta 20 000 caracteres, un contexto por proyecto) y `GET /proyectos/{id}/contexto` (devuelve texto vacío si no hay contexto). Código en la rama `feat/plataforma/api-carga-contexto`; pruebas en `api/tests/test_contexto.py`.
- **Web (A16.3, Diego):** el cuadro de contexto (escribir o subir `.md`/`.txt`) que se guarda con ese `PUT`.
- **Qué queda para después:** procesar el contexto con IA y revisar sus elementos pertenece a CU-12 (A07 y A09). Hoy se guarda un solo contexto por proyecto, sin historial de versiones.

## Cambios respecto a la v1

| Qué cambió | Por qué |
|---|---|
| **Precondición:** de «está en el proceso de carga de un proyecto» a «inició sesión y tiene un proyecto propio creado». | El contexto se guarda aparte del código, sobre un proyecto que ya existe, y solo su dueño puede guardarlo (RN-05). No depende de estar cargando código. |
| **Flujo principal:** de 3 pasos a 6, alternando al desarrollador y al sistema, y el paso del sistema ahora dice qué hace («comprueba el límite de 20 000 caracteres y lo guarda, reemplazando el anterior»). | En la v1, «el sistema asocia este contexto al proyecto» no decía qué acción concreta ocurre. |
| **Adjuntar un archivo `.md` o `.txt`:** pasa del flujo principal a un flujo alterno (A1). | El camino principal es escribir en el cuadro. La pantalla lee el archivo en el navegador y pone su texto en ese mismo cuadro, así que el guardado es igual. |
| **Flujos alternos:** de «ninguno» a tres (subir archivo, editar un contexto guardado y no adjuntar contexto). | Ya existen en el sistema: se puede reemplazar el contexto y el proyecto funciona sin él (RN-08). |
| **Excepciones:** de ninguna a cinco, cada una con su mensaje exacto. | La API valida el contexto y responde con esos mensajes (límite de 20 000 caracteres, caracteres no permitidos, sesión, proyecto ajeno y base de datos). |
| **Postcondición:** se añade que el contexto es visible solo para su dueño y tiene fecha de actualización, y que queda listo para procesarse con IA en CU-12. | Guardar el contexto no lo envía al modelo: el procesamiento es CU-12 y exige antes la aceptación del usuario (RN-09). |
| **RF/RN:** de RF-06 a RF-06, RN-05, RN-07 y RN-08. | La ficha ahora declara las reglas que cumple: lo suyo es solo suyo, borrar el proyecto borra el contexto y el contexto es opcional. |
