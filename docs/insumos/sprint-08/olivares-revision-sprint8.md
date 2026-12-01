# SP8-A25 · Revisión de coherencia y estilo del documento del Sprint 8

* **Actividad:** SP8-A25 · Revisión de coherencia y estilo del documento del Sprint 8 (carga M)
* **Responsable:** María Fernanda Olivares Morales · Análisis y documentación
* **Hecha por:** el coordinador (S034, lunes 16-nov por la noche). El documento del Sprint 8 no existía a las 18:00 (fecha de la
  actividad): se ensambló el lunes por la noche, después de integrar lo del sprint. Por decisión de Luis, el coordinador hizo la
  revisión y **no cuenta en contra de María Fernanda**.
* **Archivo revisado:** `entregables/sprint-08/documento-sprint-08.md` (5 698 líneas) y su PDF
  `Sentinels_Sprint-08_Documento.pdf` (202 páginas), versión del 16-nov.

## A25.1 · Hallazgos por sección

| Sección | Línea | Hallazgo | Qué se hizo |
|---|---|---|---|
| Ámbito del software | 16–77 | Sin hallazgos: introducción, descripción y objetivo siguen siendo ciertos con lo del Sprint 8. | — |
| Análisis · cambios del sprint | 340–353 | Se conserva «Cambios del análisis en el Sprint 7»; se agregó el bloque del Sprint 8 antes de «Reglas de Negocio». Coherente. | — |
| Análisis · diagrama de casos de uso | 449 | La nota decía solo lo del Sprint 7; faltaba decir que el diagrama se rehízo en el Sprint 8. | Se agregó la oración de SP8-A28. |
| Análisis · detalle de los casos de uso | 515–516 y 881 | Las fichas del cuerpo siguen siendo las del Sprint 7; las corregidas de SP8-A28 viven en el insumo. La sección «Revisión de los casos de uso al Sprint 8» lo dice, pero la nota de la línea 515 todavía habla de «la plantilla v2 en el sprint en que se construye cada caso». | Se deja anotado: pasar las fichas corregidas al cuerpo en el Sprint 9. |
| Diseño | 1326 | Sin hallazgos de contenido. Las imágenes son del diseño (datos de ejemplo), y el texto lo dice. | — |
| Desarrollo · contrato | 1390–1425 | La tabla del contrato v0.8 no tenía las rutas nuevas del sprint (`GET /inicio`, `GET`/`PUT /proyectos/{id}/archivos/contenido`, `GET /proyectos/{id}/versiones`), aunque sí están en `toribio-api-v0-8.yaml` y en la API. | Se agregaron las 4 filas. |
| Desarrollo · lo construido | 1586 | Cifras comprobadas contra la medición: 1148 pruebas de la API con Docker, 397 de la web; tabla de A06 y de tiempos iguales a los insumos. | — |
| Planeación · Sprint 8 | 4259 | Sin hallazgos de cifras (ver A25.2). Estilo: el símbolo «–» para «bloqueada» se explica en el párrafo de arriba de la tabla. | — |
| Planeación · «no puede afirmar» | 4724 | Coherente con la sección de pruebas de aceptación: AC-S8-04 a 09 «no se pudo» por falta de despliegue. | — |
| Anexos · aceptación y métricas | 5232 y 5295 | Exactitud 96.3 % y completitud 80 % iguales a `olivares-funcionalidad-s8.md`. | — |
| Matriz de trazabilidad | 5398 | RF-20 en el Sprint 8: correcto. | — |
| Referencias | 5448 | Las 9 referencias nuevas del glosario se habían pegado al final, fuera del orden alfabético y sin el guion de la lista. | Se ordenaron dentro de la lista. |
| Glosario | 5581 | 10 términos nuevos de SP8-A29 (uno ya existía); orden alfabético correcto. | — |

## A25.2 · Porcentajes y ✓/✗ contra la tabla de avance

Comprobado **por script** contra el texto del PDF (`pdftotext`), no a ojo:

- Las 28 filas de la tabla «Planeación de actividades de Sprint 8» (PDF, págs. 150–152) tienen las mismas marcas ✓/✗/– y el
  mismo % que `medido-sp08.json`: **28 de 28 coinciden**.
- Las 11 filas de «Cumplimiento por integrante» coinciden con el JSON: **11 de 11**.
- El promedio del texto (**96 %**) es el del JSON (`promedio_pct_actividades`).
- El índice se lee completo: llega hasta «Repositorio y tablero», y cada sección nueva del Sprint 8 aparece con su página
  (casos de uso p. 40, pantallas p. 64, lo construido p. 73, planeación p. 150, aceptación p. 185, métricas p. 187).
