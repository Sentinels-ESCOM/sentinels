# SP5-A19 · Movimiento sobrio en la web

- **Responsable:** Alma Jessica Toribio Segura · **Subequipo:** Plataforma
- **Rama:** `feat/plataforma/movimiento` · **PR de código:** #212 (`41ba16a`)
- **Especificación de referencia:** `docs/insumos/sprint-05/ortiz-movimiento-s5.md` (Hannia Ortiz) y `design/sistema.md` §10 («Movimiento»)

| Sub | Estado | Evidencia |
|---|---|---|
| A19.1 | Completa | Esqueletos estáticos (`Skeleton`) y aparición sobria (`.animar-aparicion`) en `/proyectos`, `/proyectos/[id]` y `/proyectos/[id]/analisis` · Sección 1 y `capturas-a19/a19-esqueletos-carga.png` |
| A19.2 | Completa | Regla `@media (prefers-reduced-motion: reduce)` aislada en `web/src/app/movimiento.css` (sin tocar `globals.css`) · Sección 2 |
| A19.3 | Completa | Capturas comparativas con «reducir movimiento» sin activar (`no-preference`) y activado (`reduce`) · Sección 3 |

---

## 1. Esqueletos estáticos y transiciones de aparición (A19.1)

**Qué se hizo:**

1. **Hoja dedicada `web/src/app/movimiento.css` (`l. 1-38`):** como `web/src/app/globals.css` se genera automáticamente mediante `npm run tokens`, las animaciones se colocaron en `web/src/app/movimiento.css` y se importaron en `web/src/app/layout.tsx` (`l. 8`) inmediatamente después de `./globals.css`. Así `npm run tokens` conserva `globals.css` sin diferencias.
2. **Esqueletos de carga estáticos (`design/sistema.md` §10 y §12.10):** se reemplazaron los textos planos de espera por composiciones con el componente `<Skeleton />` (`web/src/components/ui/skeleton.tsx:4-13`, `rounded-sm bg-borde`, sin `animate-pulse`):
   - **Lista de proyectos (`web/src/app/proyectos/page.tsx:184-200`):** 3 tarjetas esqueleto con `aria-label="Cargando proyectos"` mientras resuelve `GET /proyectos`.
   - **Detalle del proyecto (`web/src/app/proyectos/[id]/page.tsx:291-318`):** esqueletos para la tarjeta de pestañas de carga y la tarjeta de contexto mientras `cargandoInicial` está activo (`aria-label="Cargando información del proyecto"`).
   - **Tablero de hallazgos (`web/src/app/proyectos/[id]/analisis/page.tsx:192-229`):** 4 tarjetas esqueleto para la tira de conteo, tabla de hallazgos y panel lateral mientras `estado.tipo === 'cargando'` (`aria-label="Cargando análisis"`).
3. **Aparición suave al terminar la carga (`.animar-aparicion`):** utiliza `@keyframes aparecer-suave` (`movimiento.css:4-13`), que interpola `opacity: 0 → 1` y `transform: scale(0.97) → scale(1)` durante `var(--duracion-base)` (`220 ms`) con la curva `var(--ease-salida)` (`cubic-bezier(0.23, 1, 0.32, 1)`):
   - Contenedor de la lista y buscador en `/proyectos` (`proyectos/page.tsx:215`).
   - Contenedor de secciones en `/proyectos/[id]` (`[id]/page.tsx:320`).
   - Contenedor del tablero (`TiraConteo`, filtros y tabla) en `/proyectos/[id]/analisis` (`analisis/page.tsx:247`).
   - Tarjeta `DetalleHallazgo` al seleccionar un renglón de la tabla (`components/sentinels/detalle-hallazgo.tsx:28`).
4. **Elementos que permanecen sin animación (`ortiz-movimiento-s5.md`):** la tira de conteos por severidad (`TiraConteo`), el filtrado por severidad o por tipo de problema, el cambio de tema claro/oscuro, el texto «Analizando…» y los mensajes de error no tienen desplazamientos ni escalas decorativas.

### Captura de A19.1 — Esqueletos de carga estáticos

![Esqueletos de carga estáticos en el tablero y en la lista de proyectos](capturas-a19/a19-esqueletos-carga.png)

---

## 2. Respeto a `prefers-reduced-motion: reduce` (A19.2)

En `web/src/app/movimiento.css` (`l. 15-38`) se implementó el soporte para la preferencia de accesibilidad del sistema operativo:

```css
@keyframes aparecer-opacidad {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.animar-aparicion {
  animation: aparecer-suave var(--duracion-base) var(--ease-salida) forwards;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
  .animar-aparicion {
    animation: aparecer-opacidad var(--duracion-base) var(--ease-salida) forwards !important;
  }
}
```

- **Eliminación de escalas:** `.animar-aparicion` sustituye `aparecer-suave` por `aparecer-opacidad`, conservando únicamente el cambio de opacidad (`0 → 1`) sin `transform: scale(0.97)`.
- **Eliminación del giro de carga:** la regla global `animation-duration: 0.01ms !important` y `animation-iteration-count: 1 !important` detiene cualquier ícono con `.animate-spin`.
- **Eliminación de escala en botones:** `transition-duration: 0.01ms !important` anula la transición de escala `active:pointer-fine:scale-[0.98]` de los botones.

---

## 3. Evidencia con «reducir movimiento» sin activar y activado (A19.3)

Se verificó el comportamiento en Google Chrome emulando ambos estados de `prefers-reduced-motion` e inspeccionando los estilos computados (`window.getComputedStyle`) sobre el contenedor del tablero (`analisis/page.tsx:247`), la tarjeta `DetalleHallazgo` (`detalle-hallazgo.tsx:28`), el indicador `.animate-spin` y el botón primario:

| Propiedad inspeccionada en el navegador | Sin activar (`prefers-reduced-motion: no-preference`) | Activado (`prefers-reduced-motion: reduce`) |
|---|---|---|
| `matchMedia('(prefers-reduced-motion: reduce)').matches` | `false` | `true` |
| `getComputedStyle(.animar-aparicion).animationName` | `"aparecer-suave"` | `"aparecer-opacidad"` |
| Keyframes aplicados en `.animar-aparicion` | `opacity: 0 → 1` y `transform: scale(0.97) → scale(1)` | Solo `opacity: 0 → 1` (sin `transform` de escala) |
| `getComputedStyle(.animar-aparicion).animationDuration` | `0.22s` (`var(--duracion-base)`) | `0.22s` (`var(--duracion-base)`, solo opacidad) |
| `getComputedStyle(.animar-aparicion).animationTimingFunction` | `cubic-bezier(0.23, 1, 0.32, 1)` (`var(--ease-salida)`) | `cubic-bezier(0.23, 1, 0.32, 1)` (`var(--ease-salida)`) |
| `getComputedStyle(.animate-spin).animationDuration` | `1s` (giro activo) | `1e-05s` (`0.01ms !important`, giro anulado) |
| `getComputedStyle([data-slot="button"]).transitionDuration` | `0.15s` (`150ms`, `var(--duracion-rapida)`) | `1e-05s` (`0.01ms !important`, escala anulada) |
| Esqueletos (`data-slot="skeleton"`) | Estáticos (`rounded-sm bg-borde`, sin pulso) | Estáticos (`rounded-sm bg-borde`, sin pulso) |

### 3.1 Con «reducir movimiento» sin activar (`prefers-reduced-motion: no-preference`)

![Tablero y Detalle del hallazgo con reducir movimiento sin activar](capturas-a19/a19-movimiento-normal.png)

### 3.2 Con «reducir movimiento» activado (`prefers-reduced-motion: reduce`)

![Tablero y Detalle del hallazgo con reducir movimiento activado](capturas-a19/a19-movimiento-reducido.png)

---

## 4. Validación automatizada

Comandos ejecutados desde `web/` sobre la rama actualizada con `develop`:

- **`npm run tokens` y `git diff web/src/app/globals.css`:** `0` diferencias (`globals.css` intacto).
- **`npm run contraste`:** `166 aprobados · 0 reprobados · 20 saltados`.
- **`npm run lint`:** `0` errores, `0` advertencias.
- **`npx vitest run`:** `12` archivos de prueba, **91 de 91 pruebas aprobadas**.
- **Comprobaciones `grep` del sistema de diseño (`design/sistema.md` §8.5):** `0` coincidencias en ambos comandos:

```text
grep -rnE "(zinc|slate|cyan|indigo|violet|emerald|amber)-[0-9]{2,3}" web/src            -> 0 líneas
grep -rnE "(^|[[:space:]"'\`])dark:[a-z]" web/src --include=*.tsx --include=*.ts       -> 0 líneas
```

- **`npm run build` (`next build --turbopack`):** compilación exitosa de las 14 rutas:

```text
   ▲ Next.js 15.5.27 (Turbopack)
 ✓ Compiled successfully in 6.2s
 ✓ Linting and checking validity of types
 ✓ Collecting page data
 ✓ Generating static pages (14/14)
 ✓ Finalizing page optimization

Route (app)                         Size  First Load JS
┌ ○ /                                0 B         251 kB
├ ○ /_not-found                      0 B         251 kB
├ ○ /ajustes                      1.5 kB         253 kB
├ ƒ /auth/callback                   0 B            0 B
├ ○ /diseno                      7.36 kB         258 kB
├ ƒ /entrar                          0 B         255 kB
├ ○ /github/callback             1.88 kB         253 kB
├ ƒ /nueva-contrasena                0 B         255 kB
├ ○ /proyectos                   7.65 kB         259 kB
├ ƒ /proyectos/[id]              7.58 kB         259 kB
├ ƒ /proyectos/[id]/analisis     8.15 kB         259 kB
├ ƒ /proyectos/[id]/contexto     4.51 kB         256 kB
├ ○ /recuperar                       0 B         255 kB
└ ○ /registro                        0 B         255 kB
```
