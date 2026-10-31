# SP6-A15 · Tablero de hallazgos rediseñado

Responsable: Juan José Valois Domínguez (Plataforma) · rama `feat/plataforma/tablero-s6` (desde `develop` 390f84f) ·
diseños «Tablero de hallazgos · laptop» y «· teléfono» (`design/pantallas/sp06/`).

## Qué cambió

- Una sola barra de filtros (`components/sentinels/filtros-tablero.tsx`): severidad y tipo de problema, cada conteo es un
  botón con `aria-pressed`, y «Mostrando X de Y». En teléfono, conteos en rejilla de 4 y tipos como chips con
  desplazamiento horizontal propio.
- Tabla `table-fixed` con las columnas y anchos del diseño: Severidad 96 px · Archivo:línea 30 % · Hallazgo · Regla 76 px ·
  Tipo 132 px; el texto cortado lleva `title` con el texto completo. Ordenada por severidad (crítica primero) y paginada
  de 25 en 25 («1–25 de 89», Anterior / Siguiente) (`components/sentinels/hallazgos-tablero.tsx`).
- Detalle de 400 px a la derecha con `ListaDetalle` (SP6-A12). En teléfono y tableta el detalle se abre a pantalla completa
  con «Volver al tablero».
- En teléfono, un hallazgo por tarjeta (severidad, RF, mensaje, archivo:línea) y «Ver 25 más».
- Los conteos se calculan sobre la misma lista que se muestra (`lib/tablero.ts`), así coinciden con los renglones (RF-25).

## Subactividades

| Id | Estado | Evidencia |
|---|---|---|
| SP6-A15.1 | Código listo; falta la captura en Vercel en 1366 px | Pendiente del despliegue |
| SP6-A15.2 | Código listo; falta A11 en verde en 390 px y la captura | A11 aún no está integrada a `develop` |
| SP6-A15.3 | Hecha | `src/lib/tablero.test.ts`, salida abajo |
| SP6-A15.4 | Pendiente | Capturas en Vercel en claro y oscuro, 1366 px y teléfono |

## Salida de la prueba (SP6-A15.3)

```
npx vitest run
 Test Files  17 passed (17)
      Tests  134 passed (134)
```

`src/lib/tablero.test.ts` (17 casos): conteo por severidad, filtro por severidad, por tipo y combinado, renglones de cada
botón iguales a su conteo, orden por severidad, paginación (1–25 de 89, 76–89 de 89) y formato de la fecha.

## Capturas

Pendientes: se toman en Vercel después del despliegue, con la barra de direcciones visible y sin editar.

- 1366 px, claro: _pendiente_
- 1366 px, oscuro: _pendiente_
- 390 px (herramientas de desarrollador), claro: _pendiente_
- 390 px, oscuro: _pendiente_

## Lo que se dejó como estaba y por qué

- El botón «Resumir con IA» sigue dentro del bloque de SP6-A07 (Jorge) y no en el encabezado, porque el resumen no es parte
  de A15.
- El contenido del detalle (`DetalleHallazgo`) no se rediseñó; solo cambió su columna, que ahora mide 400 px.
- `PaginaApp ancho="tablero"` mide 1152 px; en el diseño el contenido mide 1280 px. Se respetó la primitiva de SP6-A12.
