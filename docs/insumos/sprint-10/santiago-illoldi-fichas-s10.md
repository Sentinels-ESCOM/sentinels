# SP10-A23 · Fichas de los casos de uso al día con la versión final

- **Actividad:** SP10-A23 · Fichas de los casos de uso al día con la versión final (carga M, 2 puntos)
- **Responsable:** Francisco Javier Santiago Illoldi · Análisis y documentación
- **Archivo:** `docs/insumos/sprint-10/santiago-illoldi-fichas-s10.md`
- **Entrega:** sábado 28-nov 20:00, sin prórroga
- **Fuente:** `ortiz-casos-uso-s8.md` (fichas v2 del Sprint 8), la tabla de la sección 1 de `santiago-illoldi-plan-funcionalidad-s9.md` y la versión candidata desplegada el jueves 26-nov a las 22:00. **Versión probada:** pie de la web: 0.1.0 · fecha y hora de la revisión: 28 de noviembre de 2026 17:04 · computadora: Francisco HP Victus

> **Cómo usar este borrador.** Es un esqueleto. Todo lo marcado **[VERIFICAR]** se comprueba abriendo la pantalla desplegada (Vercel, nunca localhost) y se corrige con lo que se ve, no con lo que decía la ficha vieja. Adapta el formato de las fichas nuevas al que usa `ortiz-casos-uso-s8.md`.

## Estado de las subactividades

| Id | Se da por hecha cuando… | Estado | Evidencia |
|---|---|---|---|
| A23.1 | Los tres archivos del Sprint 9 movidos de la raíz a `docs/insumos/sprint-09/` con `git mv` | Hecho | Commit del `git mv`: `f4a28c0` |
| A23.2 | Cada ficha que A32.1 marcó «cambió» corregida con lo que hace la versión candidata, y lo que pasa con CU-11 dicho | En curso (CU-09 ya tiene borrador) | Sección 2 |
| A23.3 | CU-07 y CU-08 escritas contra lo desplegado, y CU-10 marcado fuera de alcance con su motivo | En curso | Secciones 3 y 4 |

**No incluye:** cambiar el sistema para que coincida con una ficha.

## 1 · Mover los tres archivos (A23.1)

Primero confirma los nombres exactos que están en la raíz de tu rama:

```bash
git switch develop
git pull --ff-only origin develop
git switch -c docs/fichas-s10
ls *.md
```

Luego, con los nombres que de verdad salgan (los tres del Sprint 9: aceptación, plan de funcionalidad y ejecución):

```bash
git mv santiago-illoldi-aceptacion-s9.md docs/insumos/sprint-09/
git mv santiago-illoldi-plan-funcionalidad-s9.md docs/insumos/sprint-09/
git mv santiago-illoldi-ejecucion-s9.md docs/insumos/sprint-09/
git commit -m "docs: mueve mis tres archivos del Sprint 9 a sprint-09 (SP10-A23.1, PA-038.3)"
git push -u origin docs/fichas-s10
```


## 2 · Fichas marcadas «cambió» (A23.2)

Se llena abriendo cada caso de uso en la versión candidata. Las pistas de la columna 3 salen de la revisión de Hannia en el Sprint 8; son solo lo que hay que mirar primero.

| Id | Caso de uso | Qué mirar primero | Contra lo desplegado (coincide / cambió / ya no existe) | Qué dice ahora la pantalla (si cambió) | Ficha corregida |
|---|---|---|---|---|---|
| CU-01 | Registrarse, iniciar sesión y recuperar contraseña | Sin cambios en S8 | **Coincide** | | ✓ |
| CU-02 | Gestionar proyectos | Sin cambios en S8 | **Coincide** | | ✓ |
| CU-03 | Cargar código | Al conectar GitHub usa la cuenta abierta en el navegador y no deja elegir otra | **Cambió** | Aunque aparece un mensaje <<Okay, Sentinels ESCOM was updated for the @paquito123santiago-prog account.>>, al regresar no tiene cargado nada y aparece Github sin conectar | ✗ |
| CU-04 | Adjuntar contexto | Sin cambios en S8 | **Coincide** | | ✓ |
| CU-05 | Lanzar un análisis | Sin archivos `.py` muestra «Este proyecto no tiene archivos Python que analizar.» y no ofrece subir código | **Coincide** | | ✓ |
| CU-06 | Consultar el tablero y el detalle | Indicador de espera y error con «reintentar»; filtros nuevos de SP9-A01 | **Coincide** | | ✓ |
| CU-09 | Administrar cuotas, reglas y proveedor | Mensajes exactos de T09.1 a T09.9 | cambió (T09.2, T09.4, T09.5, T09.7 y las cuotas por cuenta) | Ver «CU-09 · lo que cambió» más abajo | ✗ |
| CU-12 | Procesar el contexto con IA | Texto del mensaje de «sin aceptación» | **Coincide** | | ✓ |
| CU-13 | Explicar un hallazgo | «Generando explicación»; mensaje de límite de consultas | **Coincide** | | ✓ |
| CU-14 | Proponer alternativas y medir la mejora | Espera «hasta un minuto»; error 503 con «Reintentar» | **Coincide** | | ✓ |
| CU-15 | Generar pruebas | No había opción visible en la interfaz | **Coincide** | | ✓ |
| CU-16 | Validar una alternativa | «No se pudo validar» por entorno aislado; a veces solo hay una alternativa | **Coincide** | | ✓ |
| CU-17 | Resumir y priorizar el diagnóstico | «Resumiendo» y tarjeta con modelo, versión, tokens y hallazgos | **Coincide** | | ✓ |

Cada ficha que quede «cambió» se corrige aquí abajo o en su archivo, con el texto que la pantalla muestra hoy.

### CU-09 · lo que cambió (borrador desde las capturas de T09.1 a T09.9, 27-nov, versión candidata)

Se corrigen solo las trayectorias que quedaron **Cambió la ficha**. T09.1 y T09.3 quedaron **Falla**: la ficha no se toca y se espera a lo que decida Luis Fernando (arreglar el sistema o sacarlo de v1.0).

| Parte de la ficha v2 | Dice la ficha v2 | Lo que hace hoy la pantalla | Trayectoria |
|---|---|---|---|
| Cuotas (paso 2, RF-28, RN-04) | Cuota de consultas y de análisis por día **por usuario** | Hay **una sola** cuota, «Consultas por día» (entero de 0 a 1000), y la pantalla dice «Aplica a todas las cuentas». No hay cuota de análisis por día ni cuota por cuenta | Nota de cuotas, T09.7 |
| Flujo alterno [A] Cancelar | El administrador selecciona «Cancelar» (paso 3) | No hay «Cancelar» en el formulario. Al pulsar «Guardar cambios» sale «¿Guardar la configuración?», con el cambio (por ejemplo 20 → 21), «Cancelar» y «Sí, guardar». Con «Cancelar» el valor queda como estaba | T09.2 |
| Flujo alterno [C] y paso 6 | Muestra cuántas aceptaciones dejan de valer y pide confirmar | El diálogo «¿Guardar la configuración?» aparece con cualquier cambio. Con otro proveedor dice «Cada persona tendrá que aceptar otra vez…», sin decir cuántas aceptaciones dejan de valer. A la persona se le pide la aceptación con la información del nuevo proveedor | T09.4 |
| Excepción [E1] | «La cuota debe ser un número entero mayor o igual a 0.» | «La cuota debe ser un número entero de 0 a 1000.» (con `-1000` y con `2.5`) | T09.5 |
| Excepción [E3] | «Llegaste al límite de consultas a la IA de hoy; el análisis estático sigue disponible. El límite se renueva a las 00:00, hora del centro de México.» | «Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.» Con el límite en 1 seguía diciendo 20 | T09.7 |


### CU-11

CU-11 no aparece en el documento del Sprint 8 y el identificador está reservado. Lo que pasa con él: <<Sí, es que Hannia no lo ha subido>> (**[VERIFICAR]** con Luis Fernando: «¿CU-11 se descartó o falta? ¿Hay algo en la web que le corresponda?»). Respuesta de Luis y fecha: 28 de noviembre de 2026 a 11:58.

## 3 · CU-07 · Exportar el reporte (RF-26) (A23.3)

**[VERIFICAR]** cada línea en la pantalla desplegada.

| Campo | Contenido |
|---|---|
| Actor | Usuario con sesión, dueño del proyecto |
| Precondición | El proyecto tiene un análisis terminado |
| Postcondición | El usuario tiene el reporte en JSON o en PDF; **no se gasta cuota** |
| Trayectoria principal | 1. El usuario abre el reporte del análisis. 2. Pulsa «Exportar JSON»: se descarga `sentinels-<proyecto>-<fecha>.json`. 3. O pulsa «Exportar PDF»: se abre la vista de impresión del navegador sin barra ni botones y guarda el PDF. |
| Alternativas | A1. El JSON cumple `api/app/reporte.schema.json`. A2. El PDF trae los mismos hallazgos que la pantalla. |
| Excepciones | E1. Otra cuenta pide el reporte: 404, sin datos del dueño. E2. Un análisis que no es de ese proyecto: 404. |
| Reglas y requerimientos | RF-26; criterio: el PDF tiene los mismos hallazgos que la pantalla y el JSON cumple el esquema |
| Lo que dice hoy la pantalla | Botones: <<Descargar JSON>> e <<Imprimir/Guardar como PDF>> · ruta: https://sentinels-web-phi.vercel.app/proyectos/[id proyecto]/reporte · texto de los errores: <<Este proyecto no existe o no es tuyo. Revisa la dirección o elige alguno de tus proyectos>> |

Nota para la comparación con la ficha vieja: el original decía «elige el formato: PDF o JSON». Si la pantalla ofrece dos botones y no un selector, se escribe lo que la pantalla hace.

## 4 · CU-08 · Comparar dos análisis (RF-27) (A23.3)

**[VERIFICAR]** cada línea en la pantalla desplegada.

| Campo | Contenido |
|---|---|
| Actor | Usuario con sesión, dueño del proyecto |
| Precondición | El proyecto tiene al menos dos análisis |
| Postcondición | El usuario ve qué hallazgos son nuevos, cuáles se resolvieron y cuáles persisten |
| Trayectoria principal | 1. Abre el historial de análisis del proyecto. 2. Elige dos. 3. Pulsa comparar. 4. Ve nuevos, resueltos y persistentes; nuevos + persistentes = total del análisis nuevo y resueltos + persistentes = total del anterior. |
| Alternativas | A1. Sin cambios entre los dos: todo persiste. |
| Excepciones | E1. Con un solo análisis, no ofrece comparar o lo explica. E2. El historial de otra cuenta no se muestra (404 o «no encontrado»). |
| Reglas y requerimientos | RF-27 |
| Lo que dice hoy la pantalla | Nombres de botones y columnas: **No existen** · mensaje con un solo análisis:**No existen** |

## 5 · CU-10 · Administrar cuentas: fuera de alcance (A23.3)

**Estado: fuera de alcance de v1.0.**

**Motivo:** la guía del Sprint 10, sección 1.2 («Lo que no entra»), deja fuera «bloquear o eliminar cuentas (RF-31)». La ficha original se conserva en `docs/insumos/sprint-08/ortiz-casos-uso-s8` sin cambios y no se prueba; las trayectorias T10.1 a T10.3 del plan salen como «No se pudo (planeado)» y no entran en ningún cálculo. **[VERIFICAR]** con Luis Fernando si T10.1 a T10.3 se excluyen del denominador de A09 (afecta el conteo de 105).

## Qué hice, con mis palabras

Me cancargué de verificar los 16 casos de uso, en específico de corroborar que lo desplegado coincida con lo estipulado en el <<docs/insumos/sprint-08/ortiz-casos-uso-s8>>, debo verificar que los textos y las pantallas correspondan a lo estipulado y en caso de que no sea así, notificar lo que cambió, dónde cambió y cuál es el cambio actual.