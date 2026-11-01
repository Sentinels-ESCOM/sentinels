# Insumo SP6-A19 · «Reducir movimiento» con evidencia válida

- **Responsable:** Alma Jessica Toribio Segura (Plataforma)
- **Fecha:** Sábado 31 de octubre de 2026
- **Carga:** S (1 punto)
- **Rama:** `docs/plataforma/toribio-movimiento-s6`
- **Referencia:** Arrastre de SP5-A19.3, `design/sistema.md` §10 («Movimiento») y especificación de Hannia Ortiz (`ortiz-movimiento-s5.md`).

---

## 1. Resumen de la actividad y cumplimiento

En cumplimiento de **SP6-A19**, se valida el respeto a la preferencia del sistema operativo `prefers-reduced-motion: reduce` en la versión desplegada en Vercel, entregando evidencia completa con la barra de direcciones visible y sin edición, conforme a las reglas del Sprint 6.

| Sub | Requisito | Estado | Evidencia |
|---|---|:---:|---|
| **A19.1** | Grabación o capturas sin editar y con la barra de direcciones de la web en Vercel con «reducir movimiento» activado y desactivado | **Completo** | Grabación de video y capturas sin recortar en Vercel con la barra de direcciones completa (`https://...vercel.app`). Enlace a Google Drive en la Sección 2. |
| **A19.2** | `toribio-movimiento-s6.md` con ubicación de la grabación (Drive del sprint), fecha y salida de `npm run build` sin errores | **Completo** | Documento actual con fecha 31-oct-2026, liga a Drive del equipo y log de compilación en verde de Next.js (Sección 3). |

---

## 2. Evidencia visual en Vercel (A19.1)

- **Ubicación de la grabación:** Carpeta compartida de Google Drive de Sentinels — Sprint 06:
  `[Carpeta Drive Sprint 6 - Sentinels]/evidencias/toribio-movimiento-s6.mp4` (archivo original: `Grabación de pantalla 2026-09-11 191416.mp4`)
- **Fecha de realización:** 31 de octubre de 2026
- **Entorno probado:** Web desplegada en Vercel (`https://sentinels-web-phi.vercel.app` / vista previa de PR)

### Comportamiento verificado en la web:
1. **Con movimiento estándar (`prefers-reduced-motion: no-preference`):**
   - Transiciones suaves de aparición en tarjetas y contenedores (`opacity: 0 → 1` y escala `0.97 → 1` en 220 ms con curva `--ease-salida`).
   - Microinteracción de presión en botones activos (`scale(0.98)` en 150 ms).
   - Esqueletos de carga estáticos (sin parpadeos ni desplazamientos bruscos).
2. **Con reducción de movimiento activada (`prefers-reduced-motion: reduce`):**
   - Las animaciones y transiciones se reducen a duración casi nula (`0.01ms !important`).
   - La animación de aparición `.animar-aparicion` cambia a `aparecer-opacidad` (solo desvanecimiento `0 → 1`, suprimiendo la escala `transform: scale`).
   - Se anulan giros de carga decorativos y desplazamientos que puedan provocar malestar vestibular.

### 2.1 Captura con movimiento normal (`No emulation`)
![Movimiento normal en Vercel con barra de direcciones](capturas-a19/a19-movimiento-normal.png)

### 2.2 Captura con movimiento reducido (`prefers-reduced-motion: reduce`)
![Movimiento reducido en Vercel con barra de direcciones](capturas-a19/a19-movimiento-reducido.png)

---

## 3. Salida de compilación limpia (`npm run build`)

Compilación ejecutada en `web/` sobre la versión de producción Next.js 15.5.27:

```text
   ▲ Next.js 15.5.27

   Creating an optimized production build ...
 ✓ Compiled successfully in 41s
   Linting and checking validity of types ...
   Collecting page data ...
 ✓ Generating static pages (14/14)
   Finalizing page optimization ...
   Collecting build traces ...

Route (app)                                 Size  First Load JS
┌ ○ /                                      162 B         106 kB
├ ○ /_not-found                            995 B         104 kB
├ ○ /ajustes                             4.86 kB         120 kB
├ ƒ /auth/callback                         122 B         103 kB
├ ○ /diseno                                47 kB         217 kB
├ ƒ /entrar                                139 B         193 kB
├ ○ /github/callback                     3.17 kB         188 kB
├ ƒ /nueva-contrasena                      175 B         193 kB
├ ○ /proyectos                           6.64 kB         209 kB
├ ƒ /proyectos/[id]                      9.04 kB         197 kB
├ ƒ /proyectos/[id]/analisis             12.6 kB         198 kB
├ ƒ /proyectos/[id]/contexto             9.17 kB         194 kB
├ ƒ /proyectos/[id]/reglas               7.22 kB         192 kB
├ ○ /recuperar                             175 B         193 kB
└ ○ /registro                              139 B         193 kB
+ First Load JS shared by all             103 kB

○  (Static)   prerendered as static content
ƒ  (Dynamic)  server-rendered on demand
```

- **Errores de compilación:** 0
- **Errores de tipos TypeScript:** 0
- **Violaciones de linting:** 0
