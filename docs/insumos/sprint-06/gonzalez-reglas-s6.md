# SP6-A21 · Reglas de negocio que se entienden

- **Responsable:** Diego González Hernández (Plataforma)
- **Rama:** `feat/plataforma/reglas-negocio` · **Padre:** `390f84f` (develop, 31-oct)
- **Diseño:** «Reglas de negocio», en `design/pantallas/sp06/fuentes/Reglas-negocio.dc.html`
- **No incluye:** «Probar una regla ahora» (SP6-A18, Jessica)

| Sub | Estado | Evidencia |
|---|---|---|
| A21.1 | Hecha en código; captura pendiente de aplicar la migración y desplegar | Sección 2 |
| A21.2 | Hecha en código; captura pendiente | Sección 2 |
| A21.3 | Pendiente: capturas en Vercel en claro y en oscuro | Sección 3 |

## 1. Por qué cambió la API

La profesora dijo el 27-oct que el resumen de reglas «son como claves». La API ya producía el texto y la frase de
origen de cada regla, pero no había dónde leerlos: `PUT /proyectos/{id}/contexto/elementos` los guardaba en un
diccionario en memoria, sin `GET`, y se perdían al reiniciar Render. Luis Fernando eligió el 31-oct guardarlos en una
tabla de Supabase con RLS (opción 2). El detalle técnico, las pruebas y la prueba de dos cuentas están en el reporte
`docs/reportes/SP6-A21-reglas-negocio.md`.

## 2. La pantalla (A21.1 y A21.2)

`web/src/app/proyectos/[id]/reglas/page.tsx` lee los dos `GET`:

- **`GET /proyectos/{id}`** da el nombre del proyecto en el enlace de regreso («← Prueba 2»). Antes esta ruta no
  existía y siempre se veía «← Volver al proyecto».
- **`GET /proyectos/{id}/contexto/elementos`** da las reglas. Cada una se muestra como en el diseño: clave en mono,
  **texto completo**, tipo («Regla de negocio», «Requerimiento» o «Caso de uso») y «De tu contexto: "…"» con la
  `frase_origen` (RF-32).
- **El subtítulo** dice cuándo se guardó y cuántas hay, como en el diseño: «Salieron del contexto que guardaste el
  26 oct 2026 · 4 reglas y 1 requerimiento · la IA las usa al explicar y al resumir».
- **Sin reglas guardadas (A21.2):** aparece el estado vacío «Todavía no hay reglas guardadas», con el botón **«Procesar
  contexto»**. El botón lleva a la pantalla de contexto, donde se procesa con IA, se revisa y se guarda, y después
  regresa aquí.
- **API apagada:** «No se pudieron leer las reglas: …» con «Reintentar». No muestra datos de ejemplo.
- **Proyecto de otra cuenta:** solo aparece «Este proyecto no existe o no es tuyo», sin reglas ni «Probar una regla».
- **Sistema de diseño:** solo tokens (`bg-superficie`, `border-borde`, `text-texto-terciario`…), `Badge`, `Empty`,
  `Skeleton` y `Alert`. No tiene colores crudos ni `dark:`.
- **Pruebas:** `web/src/lib/reglas-negocio.test.ts`, con 9 casos (conteo del subtítulo, etiquetas, fecha y errores).

## 3. Capturas (A21.3)

Se toman cuando Luis Fernando aplique la migración y se despliegue la rama. Cada captura muestra la barra de
direcciones y va sin editar.

| Captura | Qué muestra |
|---|---|
| `capturas-a21/a21-reglas-claro.png` | Reglas con texto y «De tu contexto», en claro |
| `capturas-a21/a21-reglas-oscuro.png` | La misma pantalla en oscuro |
| `capturas-a21/a21-vacio.png` | Proyecto sin reglas: estado vacío con «Procesar contexto» |
