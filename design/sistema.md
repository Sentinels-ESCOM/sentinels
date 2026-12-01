# Sistema de diseño de Sentinels — web · v2

Referencia de toda pantalla de `web/`. Si una pantalla necesita algo que no está aquí, primero se agrega aquí (token, medida o componente) y después se usa. La v1 (aprobada) queda en `design/v1/`; la v2 la amplía sin romperla.

Archivos de la v2: `design/sistema.md` (este) · `design/globals.css` (generado) · `tokens/primitivas.json`, `tokens/semanticos.claro.json`, `tokens/semanticos.oscuro.json` · `tokens/generar-globals.mjs` · `tokens/verificar-contraste.mjs` · `design/componentes.md` · `design/adr-0008-notas.md` · `design/migracion-pantallas-existentes.md` · `Hoja de sistema.dc.html` · `Muestrario v2.dc.html` · `Pantallas v2.dc.html`.

## 0. Cambios respecto a la v1

**Se conserva, sin excepción:** los 12 tokens del ADR-0007 y los 31 que agregó la v1, con el mismo nombre y el mismo valor en modo claro; todas las clases (`bg-fondo`, `text-marca`, `border-borde-control`, `text-codigo`, `rounded-md`, `shadow-capa`…); medidas, rampa tipográfica, radios, densidad y movimiento. **Ningún valor claro cambió**: ningún contraste lo exigió (`verificar-contraste.mjs` aprueba los 83 pares de uso en claro con los hex de la v1).

**Se agrega:**
1. **Modo oscuro completo** bajo `[data-tema="oscuro"]`, con el selector «Claro · Oscuro · Sistema» (next-themes). Revoca la línea «modo claro único» del ADR-0007; lo registra el ADR-0008.
2. **Tres capas de tokens**: primitivas (11 escalas, único lugar con hex) → semánticas (las de la v1, ahora alias, una vez por modo) → de componente (botón primario, botón destructivo, barra). La fuente son los tres JSON en formato DTCG; `globals.css` se regenera con `node tokens/generar-globals.mjs` y se valida con `node tokens/verificar-contraste.mjs`.
3. **Seis semánticos nuevos y la paleta de gráficas**, necesarios porque un mismo token de la v1 hacía dos trabajos que en oscuro se separan:

| Nuevo | Claro (= valor v1, sin cambio visual) | Oscuro | Por qué |
|---|---|---|---|
| `barra` | `#123C4A` (antes `bg-marca`) | `#123C4A` | `marca` en oscuro se aclara para ser texto; la barra conserva el petróleo |
| `texto-sobre-acento` | `#123C4A` (antes `text-marca` en el primario) | `#082029` | el texto del primario tiene que seguir oscuro sobre el turquesa |
| `error-relleno` | `#B42318` (antes `bg-error`) | `#FDA79C` | en oscuro `#B42318` da 2.60:1 contra la superficie |
| `texto-sobre-error` | `#FFFFFF` (antes `text-white`, corrección de la auditoría) | `#4A0204` | el destructivo ya no usa un color crudo |
| `superficie-elevada` | `#FFFFFF` | `#233035` | en oscuro, Dialog y menú suben un paso de superficie en vez de sombra |
| `codigo-borde` | `#111827` (igual al fondo del bloque, invisible) | `#6D7F86` | separa el bloque de código de la superficie oscura |
| `grafica-1…5`, `grafica-sec-1…5` | §8 | §8 | paleta de gráficas |

4. **Catálogo de estados del dominio** (§7), con una forma por familia.
5. **Correcciones de la auditoría**: `--font-sans: var(--fuente-interfaz, ui-sans-serif), …` y `--font-mono: var(--fuente-codigo, ui-monospace), …` (sin respaldo se veía Times New Roman mientras cargaba la fuente) y el fragmento de `layout.tsx` (§5); la variante destructiva usa `--boton-destructivo-texto` en vez de `text-white`.
6. **`@theme static`** en vez de `@theme`: Tailwind v4 solo emite las variables que usa alguna utilidad; sin `static`, los alias del puente a shadcn y de la capa de componente podían quedar sin valor.
7. **Datos ficticios**: correos `@example.com`; modelo Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`, ADR-0005).

**Migración de clases** (no rompe nada en claro, porque el valor es el mismo): `bg-marca` en la barra → `bg-(--barra-fondo)`; `text-marca` en el primario → la variante `primario` de `button.tsx`; `bg-error text-white` en el destructivo → la variante `destructivo`. `bg-marca` y `text-marca` siguen existiendo y siguen siendo válidos para títulos y enlaces.

## 1. Dirección

**Persona.** Una estudiante o un profesor que acaba de subir `punto-de-venta.zip` y pulsó «Analizar». Viene de su editor y va a volver a él con una lista: qué archivo, qué línea, qué tan grave, quién lo dijo.

**Verbo.** Ubicar el defecto y decidir si lo corrige. **Sensación.** La de una salida de compilador bien formateada: seca, exacta, ordenada por gravedad.

**Registros.** Consumo para cuentas · Operar para todo lo demás. **Modos:** claro (base) y oscuro (modificador).

### Mundo del producto

Conceptos: hallazgo · regla · severidad · instrumento (ruff, bandit, semgrep) · procedencia · `archivo:línea` · margen del editor (gutter) · diff · sandbox · consentimiento · enmascarado de secretos · análisis estático.

Colores que existen en ese mundo:
1. El **petróleo** de la barra de Hannia, el color de un IDE con tema oscuro azulado (`marca`, escala `petroleo`).
2. El **turquesa** de la línea agregada de un diff y del cursor de terminal (`acento`, `codigo-agregado`).
3. El **casi negro** del fondo de una terminal (`codigo-fondo`, escala `noche`).
4. El **rojo / naranja / ámbar** de los avisos de un linter (`critica`, `alta`, `media`).
5. El **gris de los números de línea** del gutter (`codigo-numero`).
6. El **salmón** de la línea borrada de un diff (`codigo-borrado`).
7. El **pizarra** de un comentario de código, que no grita (`baja`).

### Firma: la procedencia se dibuja

**Trazo sólido = lo detectó una regla. Trazo discontinuo = lo produjo un modelo.** Un elemento generado por IA lleva borde discontinuo mientras no esté validado; al validarse en sandbox o confirmarlo la persona, pasa a sólido. Funciona igual en los dos modos porque es forma, no color. Aparece en: (1) la columna «Instrumento» de la tabla, (2) el sello de la cabecera del detalle, (3) el badge `[IA]`, (4) el bloque de explicación, (5) los elementos extraídos del contexto, (6) la propuesta de diff.

### Los 3 defaults de IA que se rechazan

| Default | Alternativa |
|---|---|
| Cuatro tarjetas de métrica (número grande + etiqueta) arriba del tablero | Tira de conteo de 40 px; cada conteo es un filtro |
| Hallazgos en tarjetas con borde izquierdo de color | Tabla densa de 32 px con `archivo:línea` en mono y badge de severidad con muescas |
| La IA pintada de morado con destellos | `[IA]` en corchetes mono, modelo y versión visibles, trazo discontinuo; sin color propio |

Y en el modo oscuro, un cuarto: **invertir el turquesa** a un cian frío o un morado de «tema oscuro genérico» → el acento es el mismo `#19C7A5` en los dos modos (§4).

## 2. Densidad, profundidad y forma

- **Densidad compacta** (Operar): filas 32 px, celda 0/12, tarjeta 16, grupos 24. Consumo: **holgada**, tarjeta 32, campos 40 px.
- **Rejilla 4 px**: 4·8·12·16·20·24·32·40·48.
- **Profundidad, claro: solo bordes**, más una sombra (`shadow-capa`) para lo que flota (Dialog, menú, Toast).
- **Profundidad, oscuro: superficies + anillo de 1 px.** Las sombras no se leen sobre fondo oscuro, así que `shadow-capa` pasa a ser solo un anillo `rgb(255 255 255 / .10)` y cada capa sube un paso de luminosidad (OKLCH, matiz 224 de la marca):

| Capa | Token | Oscuro | L (OKLCH) | Paso |
|---|---|---|---|---|
| Código (hueco) | `codigo-fondo` | `#070D10` | 0.155 | −3.5 |
| Lienzo | `fondo` | `#0D1518` | 0.190 | base |
| Tarjeta | `superficie` | `#141D21` | 0.225 | +3.5 |
| Hover, cabecera de tabla | `superficie-suave` | `#1B262A` | 0.260 | +7 |
| Dialog, menú, Toast | `superficie-elevada` | `#233035` | 0.300 | +11 |

- **Radios** `sm 4 · md 8 · lg 12`: control `md`, tarjeta y diálogo `lg`, badge `sm`.
- **Iconos**: lucide-react, trazo 1.75, 16 px en controles, 20 px en Empty y Alert de página.

## 3. Tipografía

**IBM Plex Sans** (400 · 500 · 600) para la interfaz, **IBM Plex Mono** (400 · 500) para código, rutas, números de línea y versiones. OFL, autoalojadas con `next/font/google`. Razón: con la fuente del sistema, Windows, macOS y Linux truncan `archivo:línea` en lugares distintos en filas de 32 px; Plex Sans y Plex Mono comparten esqueleto; distingue `l 1 I` y `0 O`; trae cifras tabulares y diacríticos. Mismo peso en oscuro (no se adelgaza el texto claro sobre oscuro: Plex 400 se sostiene).

| Rol | Clase | Tamaño / interlineado | Peso |
|---|---|---|---|
| meta | `text-meta` | 12 / 16 | 400–500 |
| código | `text-codigo` | 13 / 20 (mono) | 400–500 |
| cuerpo | `text-cuerpo` | 14 / 20 | 400 · etiqueta 500 · valor 600 |
| cuerpo de cuenta | `text-cuerpo-cuenta` | 16 / 24 | 400–500 |
| h3 | `text-h3` | 17 / 24 | 600 |
| h2 | `text-h2` | 20 / 28 | 600 |
| h1 | `text-h1` | 24 / 32, −0.01em | 600 |
| h1 de cuenta | `text-h1-cuenta` | 25 / 32, −0.01em | 600 |
| cifra | `text-cifra` | 29 / 36 | 600 |

Operar: ratio 1.2 desde 14. Consumo (cuentas): 1.25 desde 16. `tabular-nums` en todo número; `text-balance` en títulos; `text-pretty` en párrafos; prosa máx. 72ch.

## 4. Tres capas de tokens y los dos modos

**Primitivas** (`tokens/primitivas.json` → `:root` fuera de `@theme`, así **no generan utilidades**: `bg-petroleo-800` no existe y no se puede usar en una pantalla). Escalas 50…950 en OKLCH con los valores de la v1 anclados en su paso:

- `petroleo` (de `marca`, h≈224): 50 `#EAF1F3` = fondo · 100 = marca-suave · 200 = texto-sobre-marca-suave · 800 `#123C4A` = marca · 900 / 950 = hover / activo.
- `turquesa` (de `acento`, h≈174): 50 = acento-suave · 300 = hover · 400 `#19C7A5` = acento · 500 = activo · 700 `#0B7A66` = acento-fuerte.
- `gris`: los neutros claros de los mockups (0…900), sin cambio.
- `noche`: los neutros oscuros, **con el matiz de la marca** (h 224), para modo oscuro.
- Estado: `rojo` (600 crítica, 700 error), `naranja` (600 alta), `ambar` (600 media, 700 aviso), `verde` (700 éxito), `azul` (700 info), `pizarra` (700 baja).
- `grafica` (categórica) y `alfa` (velo, anillo, sombra).

**Semánticas** (`semanticos.claro.json` → `@theme static`; `semanticos.oscuro.json` → `[data-tema="oscuro"]`). Mismos nombres, solo cambia a qué paso apuntan. Es lo único que consumen las pantallas.

**De componente** (`:root`, sin utilidades; se usan como `bg-(--boton-primario-fondo)`): solo botón primario, botón destructivo y barra, los tres lugares donde un semántico hacía doble trabajo.

### El acento en oscuro (el turquesa no se invierte)

| Uso | Claro | Oscuro | Ratio claro | Ratio oscuro |
|---|---|---|---|---|
| Relleno del primario | `turquesa-400` `#19C7A5` | `turquesa-400` `#19C7A5` (el mismo) | 2.15 s/ superficie → borde `acento-fuerte` | **7.95 s/ superficie** |
| Texto sobre el relleno | `petroleo-800` `#123C4A` | `petroleo-950` `#082029` | 5.51 | **7.81** |
| Hover (se aclara) | `turquesa-300` `#4BD6BA` | `turquesa-300` | 6.57 | 9.31 |
| Presionado | `turquesa-500` `#14B896` | `turquesa-500` | 4.70 | 6.67 |
| Acento como texto, borde, foco | `turquesa-700` `#0B7A66` | `turquesa-300` `#4BD6BA` | 5.26 | **9.47** |
| Fondo de selección / zona de carga | `turquesa-50` | `turquesa-950` `#032820` | — | — |

En oscuro el turquesa de Hannia por fin funciona como relleno sin borde de apoyo (7.95:1). El borde del primario se conserva por consistencia y en oscuro es `turquesa-300`, un filo más claro.

**Regla del hover del primario:** el hover **siempre aclara** (`turquesa-400 → turquesa-300`), en los dos modos. El texto del primario es oscuro; aclarar el relleno sube su contraste (5.51 → 6.57 en claro), oscurecerlo lo bajaría. El único paso más oscuro es el presionado (`turquesa-500`, 4.70), y ese es el piso: nada más oscuro que `turquesa-500` lleva texto encima.

### El bloque de código en oscuro

En claro, el bloque (`#111827`) es lo más oscuro de la página y se separa solo (17.74:1). En oscuro, la superficie ya es oscura, así que el bloque se vuelve **un hueco**: un paso **más oscuro** que el lienzo (`noche-950`, L 0.155, debajo del `fondo` 0.190) y un **anillo de 1 px `codigo-borde`** (`#6D7F86`, 4.10:1 contra la superficie). Se lee como pegado en la página y no flotando sobre ella. Los colores del código (texto, números, diff) son los mismos en los dos modos: el bloque no cambia, cambia lo que lo rodea.

### Elegir el modo

`next-themes` (0.4.x, compatible con React 19 y App Router). Pone `data-tema` en `<html>` **antes de pintar** con un script en línea (sin parpadeo), recuerda la elección en `localStorage` (`sentinels-tema`) y en «Sistema» sigue `prefers-color-scheme`, incluso si cambia con la página abierta. El selector «Claro · Oscuro · Sistema» vive únicamente en «Ajustes» (fuera del menú del usuario de la barra); en `/diseno` se conserva solo como demostración del sistema (DropdownMenu con `RadioGroup`). Código en `adr-0008-notas.md`.

## 5. `layout.tsx` (corrección de la auditoría incluida)

```tsx
import type { ReactNode } from "react";
import { IBM_Plex_Sans, IBM_Plex_Mono } from "next/font/google";
import { ThemeProvider } from "next-themes";
import "./globals.css";

const interfaz = IBM_Plex_Sans({ subsets: ["latin", "latin-ext"], weight: ["400", "500", "600"], variable: "--fuente-interfaz", display: "swap" });
const codigo = IBM_Plex_Mono({ subsets: ["latin"], weight: ["400", "500"], variable: "--fuente-codigo", display: "swap" });

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="es-MX" className={`${interfaz.variable} ${codigo.variable}`} suppressHydrationWarning>
      <body>
        <ThemeProvider attribute="data-tema" value={{ light: "claro", dark: "oscuro" }} defaultTheme="system" enableSystem storageKey="sentinels-tema" disableTransitionOnChange>
          {children}
        </ThemeProvider>
      </body>
    </html>
  );
}
```

`suppressHydrationWarning` va **solo** en `<html>` (next-themes le cambia el atributo antes de hidratar). `disableTransitionOnChange` evita que todos los colores se animen al cambiar de modo. `data-tema` va siempre en `<html>`: los alias de `:root` (puente a shadcn, capa de componente) se resuelven en ese mismo elemento.

## 6. Paleta semántica, claro y oscuro lado a lado

| Semántico | Claro | Primitiva | Oscuro | Primitiva |
|---|---|---|---|---|
| `fondo` | #EAF1F3 | `petroleo.50` | #0D1518 | `noche.900` |
| `superficie` | #FFFFFF | `gris.0` | #141D21 | `noche.800` |
| `superficie-suave` | #F9FAFB | `gris.50` | #1B262A | `noche.700` |
| `superficie-elevada` | #FFFFFF | `gris.0` | #233035 | `noche.600` |
| `marca` | #123C4A | `petroleo.800` | #B9CED5 | `petroleo.200` |
| `marca-hover` | #0C2C37 | `petroleo.900` | #E3EDF0 | `petroleo.100` |
| `marca-activo` | #082029 | `petroleo.950` | #EAF1F3 | `petroleo.50` |
| `marca-suave` | #E3EDF0 | `petroleo.100` | #0C2C37 | `petroleo.900` |
| `barra` | #123C4A | `petroleo.800` | #123C4A | `petroleo.800` |
| `acento` | #19C7A5 | `turquesa.400` | #19C7A5 | `turquesa.400` |
| `acento-hover` | #4BD6BA | `turquesa.300` | #4BD6BA | `turquesa.300` |
| `acento-activo` | #14B896 | `turquesa.500` | #14B896 | `turquesa.500` |
| `acento-fuerte` | #0B7A66 | `turquesa.700` | #4BD6BA | `turquesa.300` |
| `acento-suave` | #F0FDFA | `turquesa.50` | #032820 | `turquesa.950` |
| `foco` | #0B7A66 | `turquesa.700` | #4BD6BA | `turquesa.300` |
| `texto-sobre-acento` | #123C4A | `petroleo.800` | #082029 | `petroleo.950` |
| `texto` | #111827 | `gris.900` | #E2E9EC | `noche.50` |
| `texto-secundario` | #344054 | `gris.700` | #C3CCD0 | `noche.100` |
| `texto-terciario` | #475467 | `gris.600` | #9CAAB0 | `noche.200` |
| `texto-suave` | #667085 | `gris.500` | #87989F | `noche.300` |
| `texto-sobre-marca` | #FFFFFF | `gris.0` | #FFFFFF | `gris.0` |
| `texto-sobre-marca-suave` | #B9CED5 | `petroleo.200` | #B9CED5 | `petroleo.200` |
| `borde` | #E5E7EB | `gris.100` | #314046 | `noche.500` |
| `borde-control` | #7D8B96 | `gris.400` | #6D7F86 | `noche.400` |
| `critica` | #DC2626 | `rojo.600` | #F97066 | `rojo.400` |
| `alta` | #C2410C | `naranja.600` | #F97A51 | `naranja.400` |
| `media` | #A16207 | `ambar.600` | #D59651 | `ambar.400` |
| `baja` | #4A6170 | `pizarra.700` | #B0C4D2 | `pizarra.300` |
| `muesca-vacia` | #C9D2D8 | `gris.200` | #314046 | `noche.500` |
| `exito` | #1F7A4D | `verde.700` | #69B88A | `verde.400` |
| `exito-suave` | #E7F4EC | `verde.50` | #062C19 | `verde.950` |
| `aviso` | #8A5A12 | `ambar.700` | #EBB57D | `ambar.300` |
| `aviso-suave` | #FCF3DF | `ambar.50` | #361D00 | `ambar.950` |
| `error` | #B42318 | `rojo.700` | #FDA79C | `rojo.300` |
| `error-suave` | #FDEDEB | `rojo.50` | #4A0204 | `rojo.950` |
| `error-relleno` | #B42318 | `rojo.700` | #FDA79C | `rojo.300` |
| `error-hover` | #912018 | `rojo.800` | #FFCDC6 | `rojo.200` |
| `error-activo` | #7A1A13 | `rojo.900` | #F97066 | `rojo.400` |
| `texto-sobre-error` | #FFFFFF | `gris.0` | #4A0204 | `rojo.950` |
| `info` | #2B5F9E | `azul.700` | #98C4FC | `azul.300` |
| `info-suave` | #E8EFF8 | `azul.50` | #0F243F | `azul.950` |
| `codigo-fondo` | #111827 | `gris.900` | #070D10 | `noche.950` |
| `codigo-borde` | #111827 | `gris.900` | #6D7F86 | `noche.400` |
| `codigo-texto` | #E5E7EB | `gris.100` | #E5E7EB | `gris.100` |
| `codigo-numero` | #98A2B3 | `gris.300` | #98A2B3 | `gris.300` |
| `codigo-borrado` | #F97066 | `rojo.400` | #F97066 | `rojo.400` |
| `codigo-agregado` | #4BD6BA | `turquesa.300` | #4BD6BA | `turquesa.300` |
| `codigo-linea-resaltada` | #243044 | `gris.800` | #243044 | `gris.800` |
| `velo` | #1118277A | `alfa.velo-claro` | #000000A3 | `alfa.velo-oscuro` |
| `grafica-1` | #4A70B7 | `grafica.azul-claro` | #8BB1F7 | `grafica.azul-oscuro` |
| `grafica-2` | #9B548D | `grafica.ciruela-claro` | #DD96CD | `grafica.ciruela-oscuro` |
| `grafica-3` | #0F7F91 | `grafica.cian-claro` | #4AC3DA | `grafica.cian-oscuro` |
| `grafica-4` | #6C7A15 | `grafica.oliva-claro` | #ABBB67 | `grafica.oliva-oscuro` |
| `grafica-5` | #667085 | `gris.500` | #87989F | `noche.300` |
| `grafica-sec-1` | #B9CED5 | `petroleo.200` | #1C4C5C | `petroleo.700` |
| `grafica-sec-2` | #99BECD | `petroleo.300` | #316274 | `petroleo.600` |
| `grafica-sec-3` | #4B7C8F | `petroleo.500` | #4B7C8F | `petroleo.500` |
| `grafica-sec-4` | #1C4C5C | `petroleo.700` | #99BECD | `petroleo.300` |
| `grafica-sec-5` | #0C2C37 | `petroleo.900` | #E3EDF0 | `petroleo.100` |

## 7. Catálogo de estatus del dominio

Cada familia tiene **su forma**, así nada se distingue solo por color y nada choca con otra familia aunque comparta tono:

| Familia | Forma | Ejemplo |
|---|---|---|
| Severidad (RN-02) | **rectángulo** con borde y **muescas** 4·3·2·1 | `▮▮▮▮ Crítica` |
| Estado de análisis | **ícono circular** + texto, sin caja | `loader-circle` Analizando… |
| Carga de archivo | **ícono de archivo** + texto + motivo | `file-x` Rechazado: pesa 14 MB |
| Aceptación de IA | **ícono de escudo** + texto | `shield-check` Aceptada |
| Explicación [IA] | **`[IA]` en corchetes mono** + trazo sólido/discontinuo | `[IA] sin validar` |
| Acento | **solo relleno de acción o selección**; nunca un estado | botón «Analizar» |

Así, el rojo de «Crítica» (rectángulo con 4 muescas), el rojo de «Rechazado» (ícono de archivo) y el rojo del Alert de error (caja con ícono `circle-x`) nunca se confunden aunque sean de la misma familia de color.

| Familia | Nombre visible | Forma | Token | Claro (s/ superficie) | Oscuro (s/ superficie) |
|---|---|---|---|---|---|
| Análisis | En cola | `clock` | `texto-terciario` | #475467 · 7.69 | #9CAAB0 · 7.16 |
| Análisis | Analizando… | `loader-circle` | `info` | #2B5F9E · 6.49 | #98C4FC · 9.48 |
| Análisis | Terminado | `circle-check` | `exito` | #1F7A4D · 5.32 | #69B88A · 7.19 |
| Análisis | Con errores | `circle-alert` | `aviso` | #8A5A12 · 5.91 | #EBB57D · 9.32 |
| Análisis | Cancelado | `circle-slash` | `texto-terciario` | #475467 · 7.69 | #9CAAB0 · 7.16 |
| Explicación [IA] | Validada | `[IA] + borde sólido` | `exito` | #1F7A4D · 5.32 | #69B88A · 7.19 |
| Explicación [IA] | Sin validar | `[IA] + borde discontinuo` | `aviso` | #8A5A12 · 5.91 | #EBB57D · 9.32 |
| Explicación [IA] | Descartada | `[IA] + discontinuo + tachado` | `texto-suave` | #667085 · 4.97 | #87989F · 5.72 |
| Explicación [IA] | Sin explicación | `[IA] — sin borde` | `texto-suave` | #667085 · 4.97 | #87989F · 5.72 |
| Aceptación de IA | Sin aceptar | `shield-question` | `texto-terciario` | #475467 · 7.69 | #9CAAB0 · 7.16 |
| Aceptación de IA | Aceptada | `shield-check` | `exito` | #1F7A4D · 5.32 | #69B88A · 7.19 |
| Aceptación de IA | Revocada | `shield-off` | `texto-terciario` | #475467 · 7.69 | #9CAAB0 · 7.16 |
| Carga de archivo | Aceptado | `file-check` | `exito` | #1F7A4D · 5.32 | #69B88A · 7.19 |
| Carga de archivo | No analizado | `file-minus` | `aviso` | #8A5A12 · 5.91 | #EBB57D · 9.32 |
| Carga de archivo | Rechazado (con motivo) | `file-x` | `error` | #B42318 · 6.57 | #FDA79C · 9.11 |

**Pares compartidos, declarados como decisión** (base §3): `exito` lo comparten *terminado*, *aceptado*, *aceptada* y *[IA] validada* — los cuatro significan «listo, se puede confiar»; `aviso` lo comparten *con errores*, *no analizado* y *[IA] sin validar* — «revisa antes de confiar»; `texto-terciario` lo comparten *en cola*, *cancelado*, *sin aceptar* y *revocada* — «no hay nada que hacer aquí». La forma (círculo, archivo, escudo, corchetes) los separa. El mismo nombre visible tiene el mismo par en todas las pantallas.

## 8. Paleta para gráficas

Dos usos, y **ninguno compite con las severidades**:
- **Conteo por severidad**: usa los tokens de severidad (`critica`, `alta`, `media`, `baja`) **con el texto del nivel y las muescas** en cada barra; es el único lugar donde una gráfica lleva rojo/naranja/ámbar, porque el dato *es* la severidad.
- **Todo lo demás** (conteo por regla o grupo de reglas, tendencia entre análisis): la categórica. Ningún tono está entre los matices 20° y 90° (rojo, naranja, ámbar) ni es el turquesa del acento.

Categórica (`grafica-1…5`), validada en los dos modos (≥ 3:1 contra la superficie; ΔE OKLab contra severidades y acento):

| Serie | Claro | ratio s/ superficie | Oscuro | ratio s/ superficie | ΔE mín. con severidades/acento (claro · oscuro) |
|---|---|---|---|---|---|
| `grafica-1` | #4A70B7 | 4.89 | #8BB1F7 | 7.93 | 0.112 · 0.097 |
| `grafica-2` | #9B548D | 5.19 | #DD96CD | 7.59 | 0.147 · 0.128 |
| `grafica-3` | #0F7F91 | 4.70 | #4AC3DA | 8.24 | 0.092 · 0.087 |
| `grafica-4` | #6C7A15 | 4.74 | #ABBB67 | 8.18 | 0.104 · 0.105 |
| `grafica-5` | #667085 | 4.97 | #87989F | 5.72 | 0.067 · 0.141 |

ΔE OKLab mínimo entre dos series: claro 0.077 (grafica-3/grafica-5) · oscuro 0.092 (grafica-1/grafica-3).

`grafica-5` es el gris de «otros/resto»; en claro queda cerca de `baja` (ΔE 0.067) a propósito: los dos son «lo de menos». Nunca aparecen en la misma gráfica (la de severidad no usa la categórica).

Secuencial (`grafica-sec-1…5`, escala `petroleo`; en oscuro se invierte para que «más» siga siendo «más contraste»):

| Paso | Claro | ratio s/ superficie | Oscuro | ratio s/ superficie |
|---|---|---|---|---|
| `grafica-sec-1` | #B9CED5 | 1.63 | #1C4C5C | 1.82 |
| `grafica-sec-2` | #99BECD | 1.98 | #316274 | 2.55 |
| `grafica-sec-3` | #4B7C8F | 4.59 | #4B7C8F | 3.73 |
| `grafica-sec-4` | #1C4C5C | 9.38 | #99BECD | 8.64 |
| `grafica-sec-5` | #0C2C37 | 14.67 | #E3EDF0 | 14.37 |

Los pasos 1 y 2 no llegan a 3:1 contra la superficie: en un mapa de calor cada celda lleva su número, así que el color es redundante. Para barras se usa la categórica.

**Uso:** tendencia entre análisis = línea `grafica-1` (una serie → título, sin leyenda); por grupo de reglas (buenas prácticas RF-07–12 · seguridad RF-13–17 · eficiencia RF-18) = barras horizontales `grafica-1…3` con etiqueta directa; barras desde cero; etiqueta de dato nunca partida ni recortada (base §10.1).

## 9. Contrastes recalculados, por modo

Fórmula WCAG 2.x sobre los hex reales, calculada por script el 13-oct-2026 y repetible con `node tokens/verificar-contraste.mjs` (lee el CSS generado y sale con código 1 si un par de uso reprueba). Texto ≥ 4.5; bordes, foco, controles y gráficas ≥ 3.

**Resultado: 166 pares de uso aprobados (83 por modo), 0 reprobados, 20 saltados y listados** (prohibidos, rellenos resueltos con borde, decorativos).

| Primer plano / fondo | Piso | Claro | Oscuro |
|---|---|---|---|
| `texto` / `superficie` | 4.5 | 17.74 ✓ | 13.93 ✓ |
| `texto` / `fondo` | 4.5 | 15.52 ✓ | 15.03 ✓ |
| `texto` / `superficie-suave` | 4.5 | 16.98 ✓ | 12.60 ✓ |
| `texto` / `superficie-elevada` | 4.5 | 17.74 ✓ | 11.06 ✓ |
| `texto` / `acento-suave` | 4.5 | 17.01 ✓ | 12.87 ✓ |
| `texto` / `marca-suave` | 4.5 | 14.90 ✓ | 11.95 ✓ |
| `texto` / `error-suave` | 4.5 | 15.62 ✓ | 13.14 ✓ |
| `texto` / `aviso-suave` | 4.5 | 16.07 ✓ | 12.83 ✓ |
| `texto` / `exito-suave` | 4.5 | 15.67 ✓ | 12.37 ✓ |
| `texto` / `info-suave` | 4.5 | 15.32 ✓ | 12.72 ✓ |
| `texto-secundario` / `superficie` | 4.5 | 10.46 ✓ | 10.48 ✓ |
| `texto-secundario` / `fondo` | 4.5 | 9.15 ✓ | 11.31 ✓ |
| `texto-secundario` / `superficie-elevada` | 4.5 | 10.46 ✓ | 8.33 ✓ |
| `texto-terciario` / `superficie` | 4.5 | 7.69 ✓ | 7.16 ✓ |
| `texto-terciario` / `fondo` | 4.5 | 6.73 ✓ | 7.73 ✓ |
| `texto-terciario` / `superficie-suave` | 4.5 | 7.36 ✓ | 6.48 ✓ |
| `texto-terciario` / `superficie-elevada` | 4.5 | 7.69 ✓ | 5.69 ✓ |
| `texto-suave` / `superficie` | 4.5 | 4.97 ✓ | 5.72 ✓ |
| `texto-suave` / `superficie-suave` | 4.5 | 4.76 ✓ | 5.17 ✓ |
| `texto-suave` / `acento-suave` | 4.5 | 4.77 ✓ | 5.29 ✓ |
| `texto-suave` / `superficie-elevada` | 4.5 | 4.97 ✓ | 4.54 ✓ |
| `texto-suave` / `fondo` · prohibido | 4.5 | 4.35 ✗ | 6.17 ✓ |
| `texto-suave` / `marca-suave` · prohibido | 4.5 | 4.18 ✗ | 4.91 ✓ |
| `marca` / `superficie` | 4.5 | 11.86 ✓ | 10.47 ✓ |
| `marca` / `fondo` | 4.5 | 10.38 ✓ | 11.30 ✓ |
| `marca` / `superficie-suave` | 4.5 | 11.35 ✓ | 9.47 ✓ |
| `marca` / `superficie-elevada` | 4.5 | 11.86 ✓ | 8.32 ✓ |
| `marca` / `marca-suave` | 4.5 | 9.96 ✓ | 8.98 ✓ |
| `marca-hover` / `superficie` | 4.5 | 14.67 ✓ | 14.37 ✓ |
| `marca-activo` / `superficie` | 4.5 | 16.81 ✓ | 14.97 ✓ |
| `texto-sobre-acento` / `acento` | 4.5 | 5.51 ✓ | 7.81 ✓ |
| `texto-sobre-acento` / `acento-hover` | 4.5 | 6.57 ✓ | 9.31 ✓ |
| `texto-sobre-acento` / `acento-activo` | 4.5 | 4.70 ✓ | 6.67 ✓ |
| `acento-fuerte` / `superficie` | 4.5 | 5.26 ✓ | 9.47 ✓ |
| `acento-fuerte` / `fondo` | 4.5 | 4.61 ✓ | 10.22 ✓ |
| `acento-fuerte` / `acento-suave` | 4.5 | 5.05 ✓ | 8.75 ✓ |
| `acento-fuerte` / `superficie-suave` | 4.5 | 5.04 ✓ | 8.57 ✓ |
| `texto-sobre-marca` / `barra` | 4.5 | 11.86 ✓ | 11.86 ✓ |
| `texto-sobre-marca-suave` / `barra` | 4.5 | 7.26 ✓ | 7.26 ✓ |
| `critica` / `superficie` | 4.5 | 4.83 ✓ | 6.14 ✓ |
| `alta` / `superficie` | 4.5 | 5.18 ✓ | 6.46 ✓ |
| `media` / `superficie` | 4.5 | 4.92 ✓ | 6.77 ✓ |
| `baja` / `superficie` | 4.5 | 6.49 ✓ | 9.51 ✓ |
| `critica` / `fondo` · prohibido | 4.5 | 4.23 ✗ | 6.63 ✓ |
| `media` / `fondo` · prohibido | 4.5 | 4.31 ✗ | 7.31 ✓ |
| `critica` / `superficie-suave` | 4.5 | 4.62 ✓ | 5.55 ✓ |
| `exito` / `superficie` | 4.5 | 5.32 ✓ | 7.19 ✓ |
| `exito` / `exito-suave` | 4.5 | 4.70 ✓ | 6.38 ✓ |
| `exito` / `superficie-suave` | 4.5 | 5.09 ✓ | 6.50 ✓ |
| `aviso` / `superficie` | 4.5 | 5.91 ✓ | 9.32 ✓ |
| `aviso` / `aviso-suave` | 4.5 | 5.36 ✓ | 8.58 ✓ |
| `error` / `superficie` | 4.5 | 6.57 ✓ | 9.11 ✓ |
| `error` / `error-suave` | 4.5 | 5.79 ✓ | 8.59 ✓ |
| `error` / `fondo` | 4.5 | 5.75 ✓ | 9.83 ✓ |
| `error` / `superficie-elevada` | 4.5 | 6.57 ✓ | 7.24 ✓ |
| `info` / `superficie` | 4.5 | 6.49 ✓ | 9.48 ✓ |
| `info` / `info-suave` | 4.5 | 5.61 ✓ | 8.66 ✓ |
| `texto-sobre-error` / `error-relleno` | 4.5 | 6.57 ✓ | 8.59 ✓ |
| `texto-sobre-error` / `error-hover` | 4.5 | 8.66 ✓ | 11.37 ✓ |
| `texto-sobre-error` / `error-activo` | 4.5 | 10.58 ✓ | 5.79 ✓ |
| `codigo-texto` / `codigo-fondo` | 4.5 | 14.33 ✓ | 15.79 ✓ |
| `codigo-numero` / `codigo-fondo` | 4.5 | 6.89 ✓ | 7.59 ✓ |
| `codigo-borrado` / `codigo-fondo` | 4.5 | 6.37 ✓ | 7.02 ✓ |
| `codigo-agregado` / `codigo-fondo` | 4.5 | 9.82 ✓ | 10.82 ✓ |
| `codigo-texto` / `codigo-linea-resaltada` | 4.5 | 10.73 ✓ | 10.73 ✓ |
| `codigo-numero` / `codigo-linea-resaltada` | 4.5 | 5.16 ✓ | 5.16 ✓ |
| `borde-control` / `superficie` | 3 | 3.50 ✓ | 4.10 ✓ |
| `borde-control` / `superficie-suave` | 3 | 3.35 ✓ | 3.71 ✓ |
| `borde-control` / `fondo` | 3 | 3.06 ✓ | 4.42 ✓ |
| `borde-control` / `acento-suave` | 3 | 3.35 ✓ | 3.79 ✓ |
| `borde-control` / `superficie-elevada` | 3 | 3.50 ✓ | 3.25 ✓ |
| `foco` / `superficie` | 3 | 5.26 ✓ | 9.47 ✓ |
| `foco` / `fondo` | 3 | 4.61 ✓ | 10.22 ✓ |
| `foco` / `superficie-suave` | 3 | 5.04 ✓ | 8.57 ✓ |
| `foco` / `superficie-elevada` | 3 | 5.26 ✓ | 7.52 ✓ |
| `acento` / `barra` | 3 | 5.51 ✓ | 5.51 ✓ |
| `acento` / `superficie` · relleno (ver nota) | 3 | 2.15 ✗ | 7.95 ✓ |
| `error-relleno` / `superficie` | 3 | 6.57 ✓ | 9.11 ✓ |
| `error-hover` / `superficie` | 3 | 8.66 ✓ | 12.06 ✓ |
| `error-activo` / `superficie` | 3 | 10.58 ✓ | 6.14 ✓ |
| `critica` / `superficie` | 3 | 4.83 ✓ | 6.14 ✓ |
| `baja` / `superficie` | 3 | 6.49 ✓ | 9.51 ✓ |
| `aviso` / `superficie` | 3 | 5.91 ✓ | 9.32 ✓ |
| `grafica-1` / `superficie` | 3 | 4.89 ✓ | 7.93 ✓ |
| `grafica-2` / `superficie` | 3 | 5.19 ✓ | 7.59 ✓ |
| `grafica-3` / `superficie` | 3 | 4.70 ✓ | 8.24 ✓ |
| `grafica-4` / `superficie` | 3 | 4.74 ✓ | 8.18 ✓ |
| `grafica-5` / `superficie` | 3 | 4.97 ✓ | 5.72 ✓ |
| `borde` / `superficie` · decorativo | 3 | 1.24 ✗ | 1.59 ✗ |
| `muesca-vacia` / `superficie` · decorativo | 3 | 1.53 ✗ | 1.59 ✗ |
| `codigo-fondo` / `superficie` · decorativo | 3 | 17.74 ✓ | 1.14 ✗ |
| `codigo-borde` / `superficie` · decorativo | 3 | 17.74 ✓ | 4.10 ✓ |
| `barra` / `fondo` · decorativo | 3 | 10.38 ✓ | 1.56 ✗ |

Lo que obliga la tabla:
- **Claro**: el relleno `acento` (2.15) se apoya en el borde `acento-fuerte`; `texto-suave`, `critica` y `media` nunca sobre `fondo`; el foco es `acento-fuerte`, no `acento`.
- **Oscuro**: no hay pares prohibidos de uso; `texto-suave` sobre `fondo` (6.17) y las severidades sobre `fondo` pasan, pero **la regla se mantiene igual en los dos modos** (una sola regla es más fácil de cumplir que dos). La barra (`#123C4A`) contra el lienzo oscuro da 1.56: la separa un borde inferior `borde` y el cambio de matiz; es decorativo.

## 10. Movimiento

Identidad Corporativa, igual en los dos modos.

| Token | Valor | Uso |
|---|---|---|
| `--ease-marca` (curva firma) | `cubic-bezier(.2,0,0,1)` | 80 % de las transiciones: color de botón, fila, pestaña |
| `--ease-salida` | `cubic-bezier(.23,1,.32,1)` | entradas: Dialog, menú, Toast |
| `--duracion-rapida` | 150 ms | botón, fila, badge; salidas |
| `--duracion-base` | 220 ms | entrada de Dialog, menú, Toast |

**Entrada:** opacidad 0 → 1 + `scale(.97 → 1)` desde el disparador (menú) o el centro (Dialog), 220 ms, `ease-salida`. **Salida:** solo opacidad, 150 ms. **Presionar:** `scale(.98)` solo con puntero. **No se anima:** cambio de pestaña, ordenar o filtrar la tabla, navegar filas con teclado, Skeleton (estático), el cambio de modo claro/oscuro (`disableTransitionOnChange`), la tira de conteo, «Analizando…» (el ícono gira; nada más se mueve). `prefers-reduced-motion`: se quita la escala y el giro, se conserva la opacidad.

## 11. Medidas de los componentes

Sin cambio respecto a la v1 (detalle y clases por modo en `componentes.md`):

- **Botón primario** — 36 px alto · 8/16 pad · radio 8 · 14/500 · interlineado 20 · `bg-(--boton-primario-fondo) text-(--boton-primario-texto) border-(--boton-primario-borde)`.
- **Secundario / fantasma / destructivo** — mismas medidas. **Pequeño** 28 · 4/12. **De cuenta** 40 · 16/500.
- **Input** 36 · 8/12 · radio 8 · 14/400; de cuenta 40 · 16. Error 12/16/500 con ícono debajo del campo.
- **Alert** 12/16 · radio 8 · borde 1 px de estado · fondo `-suave`. **Card** radio 12 · cabecera 48 · cuerpo 16.
- **Badge de severidad** 20 · 0/6 · radio 4 · 12/500 · muescas 3×10. **Badge [IA]** 20 · 0/6 · radio 4.
- **Estado de dominio** (nuevo) — ícono 14 + texto 12/500 · separación 6 · sin caja · alto 20.
- **Tabla** fila 32 · celda 0/12 · cabecera fija 32. **Tabs** 36 · barra 2 px. **Dialog** 440 · 24 · radio 12.
- **Barra** 48 · `bg-(--barra-fondo)`; en oscuro con borde inferior `borde`.
- **Selector de modo** (nuevo) — DropdownMenu 200 px · 3 opciones de 32 px · ícono `sun` / `moon` / `monitor` 16 + texto + check.

## 12. Desviaciones declaradas

1. **Nombres de tokens en español** (la base pide inglés): ADR-0007 y el encargo.
2. **Generador propio en vez de Style Dictionary v5** (la base pide SD v5): los JSON son DTCG estándar y SD v5 los puede leer, pero `generar-globals.mjs` no tiene dependencias y produce exactamente el `globals.css` de esta entrega; SD queda como opción si entra una segunda plataforma.
3. **Neutros claros fuera del matiz de la marca**: la escala `gris` (h 240–265) viene de los mockups y no se puede cambiar; la escala `noche` (oscuro) sí tiene el matiz de la marca (h 224).
4. **Tipografía externa** (ADR-0007 decía «la del sistema»): §3.
5. **Radio de tarjeta 12** (la base dice 16), **badges radio 4** (la base dice `full`).
6. **Una sombra con estrategia de solo bordes** (claro); en oscuro, anillo.
7. **Primario con borde `acento-fuerte`** en los dos modos (en oscuro no hace falta para el contraste; se conserva por consistencia).
8. **Foco `acento-fuerte`** en vez de `ring-acento` (convenciones §8).
9. **Se editan `button.tsx`, `card.tsx`, `badge.tsx`, `tabs.tsx`, `table.tsx`** y se quitan todos los `dark:` que traen los componentes de shadcn.
10. **Skeleton estático.**
11. **La barra no cambia en oscuro** (`#123C4A` en los dos modos): es la marca; contra el lienzo oscuro da 1.56 y la separa un borde.
12. **Destructivo claro en oscuro** (`#FDA79C` con texto `#4A0204`) en vez de rojo oscuro con texto blanco: `#B42318` da 2.60 contra la superficie oscura.
13. **Secuencial con pasos bajo 3:1** (§8), con el número en cada celda.
14. **Objetivos de 44 px a 390 px** (WCAG 2.5.8 pide 24).
15. **Rampa del documento de entrega** (no es la del producto): en las láminas y artboards, etiquetas mono 13/500, nombres 17/600, títulos de lámina 29/600 y notas 14/20; lienzo del canvas `#D5DEE2`.
16. **Íconos de la maqueta** por CDN de lucide; en el código, `lucide-react`. El escudo junto a «Sentinels» marca el lugar del logotipo de Hannia.

**Al integrarse al repo (S013-P2, 13-oct-2026; auditoría `docs/auditoria-S013-diseno-v2-2026-10-13.md`):**

17. **Ruta de los tokens: `design/tokens/`** (en la entrega era `tokens/`). Donde este documento dice `node tokens/generar-globals.mjs` o `node tokens/verificar-contraste.mjs`, en el repo es `npm run tokens` y `npm run contraste` desde `web/` (o `node design/tokens/…` desde la raíz). El generador escribe en `web/src/app/globals.css` desde cualquier carpeta: la ruta de salida se resuelve contra el propio script.
18. **H1 de la auditoría v2:** el generador repetía en su línea 27 la frase «“static”: Tailwind v4 emite solo las variables usadas…»; se quitó la repetición. El `globals.css` commiteado **es** la salida del generador (se comprueba regenerando y con `git diff --exit-code`).
19. **H5 de la auditoría v2:** el muestrario `/diseno` usa como proyecto de ejemplo **`control-escolar`** (`app/alumnos.py`, `app/calificaciones.py`) en vez de «punto-de-venta», para que nadie lo lea como «Sentinels es un punto de venta». Las maquetas `.dc.html` no cambian.
20. **Script puente de modo** en `components/sentinels/proveedor-tema.tsx`: el script previo al pintado de next-themes 0.4.6 solo aplica `value` cuando `attribute="class"`; con `data-tema` escribe `dark`/`light` y lo traduce hasta hidratar, así que el modo oscuro se pintaba en claro mientras tanto. Un script de una línea, justo después del de next-themes, traduce `dark → oscuro` y `light → claro` antes de pintar. No cambia nombres, tokens ni el generador; se borra si next-themes lo corrige.
21. **`cn` local** (`web/src/lib/utils.ts`, `tailwind-merge` extendido con la rampa tipográfica): shadcn 4.21 importa `cn` del paquete npm `cn`, que toma `text-cuerpo` por un color y lo borra al combinarlo con `text-texto`. Se sustituyó por `@/lib/utils`.

## 13. Supuestos

1. Versiones de instrumentos (`ruff 0.6.9`, `bandit 1.7.9`…) ilustrativas.
2. Modelo: Gemini 3.5 Flash-Lite, identificador `gemini-3.5-flash-lite` (el ADR-0005 nombra el modelo; el identificador exacto lo da la API).
3. El mapeo RF ↔ código de herramienta (`N802`, `B110`…) es mío, sobre el catálogo de Hannia.
4. El tablero muestra el último análisis; no se diseñó el historial.
5. Estados de análisis: *con errores* = el análisis terminó pero al menos un instrumento falló; *cancelado* = lo detuvo la persona. Ninguno está escrito en los adjuntos.
6. *Revocada* = la persona retiró la aceptación de IA después de darla; las explicaciones previas se conservan marcadas.
7. *No analizado* = archivo recibido que no es `.py`; *rechazado* = no se aceptó (tamaño > 10 MB, zip dañado).
8. Aceptación de IA por proyecto. Explicación ≤ 120 palabras con tokens y latencia.
9. La gráfica de tendencia necesita al menos 2 análisis; con 1, se muestra el número (base §10.1).
10. Cuota y exportación PDF/JSON (mockup 3) no se diseñaron.
11. Menú por fila con «Cambiar nombre» es ejemplo, no requisito.
12. Datos de ejemplo inventados; correos `@example.com`.

## 14. Verificación (adme-diseno-base §12 paso 5), en los dos modos

- **Swap test.** Claro: con la fuente del sistema, el truncado de `app/clientes/direcciones_de_envio_normalizadas.py:209` cambia de punto y la mono deja de alinear con la sans (ajuste «Swap test» en Pantallas y Muestrario). Oscuro: cambiando la paleta `noche` por un gris neutro de plantilla (`#18181B`), el petróleo de la barra deja de pertenecer a la página y el turquesa se ve aplicado encima; con `noche` (h 224), barra, superficies y acento son una sola familia. Cambiando el turquesa por el cian «de tema oscuro», Sentinels deja de reconocerse.
- **Squint test.** Claro: tres bandas (barra · tira de conteo · tabla blanca con la columna de reglas). Oscuro: las mismas tres bandas por luminosidad (barra petróleo · superficie +3.5 · hover +7); lo único saturado es el primario y las muescas; el bloque de código se lee como un hueco, no como una tarjeta.
- **Signature test.** Seis lugares (§1), visibles en los dos modos porque es forma.
- **Token test.** Primitivas: `petroleo`, `turquesa`, `noche`, `pizarra`. Semánticos: `critica`, `baja`, `codigo-borrado`, `codigo-linea-resaltada`, `muesca-vacia`, `barra`, `texto-sobre-acento`. Solo existen en un analizador de código.
- **Contrastes.** §9: 83 pares de uso por modo, todos aprobados; 20 saltados, listados con su motivo. Comando: `node tokens/verificar-contraste.mjs` → código 0.
- **Estados de datos** en los dos modos (Muestrario v2 y Pantallas v2): vacío, cargando, error (API caída), dato más largo, truncado con `title`.
- **Estados de control** en los dos modos: normal, hover, foco, activo, deshabilitado, cargando para los cuatro botones; Input normal/foco/error/deshabilitado.
- **Catálogo de estados del dominio**: 15 estados en 4 familias, cada uno con forma, texto y par en los dos modos.
- **Gráficas.** Etiquetas de dato en el muestrario: 12 (4 de severidad, 3 por grupo de reglas, 5 de tendencia); partidas, recortadas o encimadas: 0.
