# CU-04 · Adjuntar contexto en lenguaje natural (ficha v2)

**Autor del caso de uso:** Alma Jessica Toribio Segura · **Actividad:** SP3-A22 · **Fecha:** 12-10-2026
**Objetivo del caso de uso:** Permitir al desarrollador escribir o subir, en lenguaje natural, cómo funciona su sistema (reglas de negocio, requerimientos, casos de uso) y guardarlo en su proyecto para que después se procese con IA. El contexto es opcional: sin él, el proyecto funciona igual.

| Campo | Descripción |
|---|---|
| **Actor(es)** | Desarrollador. |
| **Precondiciones** | El desarrollador inició sesión y tiene un proyecto propio creado. |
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
