## Medición en la web desplegada (después de SP8-A11.1) · martes 10-nov-2026, 20:54–20:57

- Web `sentinels-web-phi.vercel.app`, API en Render con `6685fb7` (#309) en vivo desde las 20:45. Cuenta de prueba del equipo. Modelo que se muestra en la tarjeta: `gemini-3.5-flash-lite`.
- Proyectos `Aceptación S6 · tienda`, `biblioteca` y `reservas`, con el análisis que ya existía (tienda del 1-nov; biblioteca y reservas del 9-nov). Antes de medir tienda comprobé que el contexto con RN-T01–T03 sigue guardado.
- Capturas: `tienda-resumen-2026-11-10.jpg`, `biblioteca-resumen-2026-11-10.jpg`, `reservas-resumen-2026-11-10.jpg`. Las tomó Claude en el Chrome de Luis.
- Consultas gastadas: **5** (de 15 a 10). **Dos fallaron** con «El servicio externo no respondió» (tienda 1, biblioteca 1) **y sí descontaron cuota**.

| Proyecto | Razones | Nombran una `RN-` del proyecto (y se relaciona) | Nombran cualquier elemento del contexto (`RN-` o `E<n>`) |
|---|---|---|---|
| tienda | 5 | 1 (#3 RN-T03: except silencioso ↔ errores del adaptador de pagos) | 1 |
| biblioteca | 3 | 1 (#3 RN-B03: except silencioso ↔ fallas de persistencia) | 2 (+ #2 E9: lectores no confiables ↔ pickle) |
| reservas | 5 | 2 (#2 RN-R01 cupo ↔ `has_capacity`; #3 RN-R02 ↔ `cancel_booking`) | 4 (+ #1 E14/E15 datos no confiables ↔ subprocess; #4 E18) |
| **Suma** | **13** | **4** | **7** |

**Lectura.** El 8-nov, con el mismo método en la web, la cifra fue **0 de 5** en los tres proyectos. Ahora las razones que citan una regla `RN-` son **4 de 13** y las que citan cualquier elemento del contexto, **7 de 13**. En tienda, dos razones más (#4 y #5) hablan del inventario y de los descuentos sin dar el identificador; esas no cuentan. Con la meta «al menos 3 de 5 por proyecto» solo `reservas` cumple, y solo si las líneas `E<n>` cuentan como contexto. Lo decide la revisión a mano (Francisco) con la definición de `aceptacion-s6.md:111-121`. **A11.1 queda sin ✓ hasta esa revisión.**
