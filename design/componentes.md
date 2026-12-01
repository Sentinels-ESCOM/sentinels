# Componentes de Sentinels sobre shadcn/ui (Radix) · v2

Igual que la v1, más el modo oscuro. **Las clases son las mismas en los dos modos**: el modo lo resuelven los tokens (`[data-tema="oscuro"]` redefine los semánticos). Por eso cada tabla da la clase y su valor en claro y en oscuro; ninguna pantalla escribe `dark:` ni `oscuro:` para colores. `oscuro:` (`@custom-variant`) queda para casos puntuales que no son color (p. ej. ocultar una imagen pensada para fondo claro).

Al instalar cada componente de shadcn: `npx shadcn@latest add <nombre>` y después quitar los `dark:` que trae:
```bash
sed -i -E 's/ ?dark:[^ "`]+//g' web/src/components/ui/*.tsx
grep -rn "dark:" web/src   # → 0 líneas
```

Foco, igual en todos: `focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco` → claro `#0B7A66` (5.26) · oscuro `#4BD6BA` (9.47). Sobre la barra: `outline-(--barra-foco)` → `#19C7A5` en los dos (5.51).

---

## Button — `components/ui/button.tsx`

```ts
const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md border text-cuerpo font-medium " +
  "transition-[background-color,border-color,color] duration-[var(--duracion-rapida)] ease-marca " +
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco " +
  "disabled:pointer-events-none disabled:bg-superficie-suave disabled:text-texto-suave disabled:border-borde " +
  "aria-busy:cursor-progress [&_svg]:size-4 [&_svg]:shrink-0 [&_svg]:stroke-[1.75] " +
  "[@media(hover:hover)]:active:scale-[.98]",
  {
    variants: {
      variant: {
        primario:    "bg-(--boton-primario-fondo) text-(--boton-primario-texto) border-(--boton-primario-borde) hover:bg-(--boton-primario-fondo-hover) active:bg-(--boton-primario-fondo-activo)",
        secundario:  "bg-superficie text-marca border-borde-control hover:bg-superficie-suave active:bg-marca-suave",
        fantasma:    "bg-transparent text-marca border-transparent hover:bg-superficie-suave active:bg-marca-suave",
        destructivo: "bg-(--boton-destructivo-fondo) text-(--boton-destructivo-texto) border-(--boton-destructivo-fondo) hover:bg-(--boton-destructivo-fondo-hover) active:bg-(--boton-destructivo-fondo-activo)",
      },
      size: { md: "h-9 px-4", sm: "h-7 px-3", cuenta: "h-10 w-full px-4 text-cuerpo-cuenta", icono: "size-9" },
    },
    defaultVariants: { variant: "secundario", size: "md" },
  },
);
```
Corrección de la auditoría: el destructivo ya no lleva `text-white`.

| Variante · estado | Clase | Claro | Oscuro |
|---|---|---|---|
| Primario · normal | `bg-(--boton-primario-fondo) text-(--boton-primario-texto) border-(--boton-primario-borde)` | `#19C7A5` / `#123C4A` / `#0B7A66` (5.51) | `#19C7A5` / `#082029` / `#4BD6BA` (7.81) |
| Primario · hover (se aclara) | `hover:bg-(--boton-primario-fondo-hover)` | `#4BD6BA` (6.57) | `#4BD6BA` (9.31) |
| Primario · activo | `active:bg-(--boton-primario-fondo-activo)` | `#14B896` (4.70) | `#14B896` (6.67) |
| Secundario · normal | `bg-superficie text-marca border-borde-control` | `#FFFFFF` / `#123C4A` / `#7D8B96` | `#141D21` / `#B9CED5` / `#6D7F86` |
| Secundario · hover | `hover:bg-superficie-suave` | `#F9FAFB` | `#1B262A` |
| Secundario · activo | `active:bg-marca-suave` | `#E3EDF0` | `#0C2C37` |
| Fantasma · normal / hover / activo | `text-marca` · `hover:bg-superficie-suave` · `active:bg-marca-suave` | igual que secundario, sin borde | igual que secundario, sin borde |
| Destructivo · normal | `bg-(--boton-destructivo-fondo) text-(--boton-destructivo-texto)` | `#B42318` / `#FFFFFF` (6.57) | `#FDA79C` / `#4A0204` (8.59) |
| Destructivo · hover | `hover:bg-(--boton-destructivo-fondo-hover)` | `#912018` (8.66) | `#FFCDC6` (11.37) |
| Destructivo · activo | `active:bg-(--boton-destructivo-fondo-activo)` | `#7A1A13` (10.58) | `#F97066` (5.79) |
| Todas · foco | `focus-visible:outline-foco` | anillo `#0B7A66` | anillo `#4BD6BA` |
| Todas · deshabilitado | `disabled:bg-superficie-suave disabled:text-texto-suave disabled:border-borde` | `#F9FAFB` / `#667085` / `#E5E7EB` | `#1B262A` / `#87989F` / `#314046` |
| Todas · cargando | `aria-busy` + `disabled` + `Loader2` girando + texto en gerundio | igual que deshabilitado | igual que deshabilitado |

## Input / Field

Clases del `Input`: `h-9 rounded-md border border-borde-control bg-superficie px-3 text-cuerpo text-texto placeholder:text-texto-suave focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco aria-invalid:border-error disabled:bg-superficie-suave disabled:text-texto-suave disabled:border-borde`. Etiqueta `text-cuerpo font-medium text-texto-secundario`; error `text-meta font-medium text-error` con `CircleAlert` 14, debajo del campo.

| Estado | Claro | Oscuro |
|---|---|---|
| Normal | fondo `#FFFFFF` · borde `#7D8B96` (3.50) · texto `#111827` | fondo `#141D21` · borde `#6D7F86` (4.10) · texto `#E2E9EC` |
| Placeholder | `#667085` (4.97) | `#87989F` (5.72) |
| Foco | anillo `#0B7A66` | anillo `#4BD6BA` |
| Error | borde y mensaje `#B42318` (6.57) | borde y mensaje `#FDA79C` (9.11) |
| Deshabilitado | `#F9FAFB` / `#667085` | `#1B262A` / `#87989F` |

## Alert

`rounded-md border px-4 py-3 text-cuerpo text-texto grid grid-cols-[16px_1fr] gap-x-3` + variante:

| Estado | Clase | Claro (borde e ícono / fondo) | Oscuro |
|---|---|---|---|
| éxito | `bg-exito-suave border-exito [&>svg]:text-exito` | `#1F7A4D` / `#E7F4EC` | `#69B88A` / `#062C19` |
| aviso | `bg-aviso-suave border-aviso [&>svg]:text-aviso` | `#8A5A12` / `#FCF3DF` | `#EBB57D` / `#361D00` |
| error | `bg-error-suave border-error [&>svg]:text-error` | `#B42318` / `#FDEDEB` | `#FDA79C` / `#4A0204` |
| info | `bg-info-suave border-info [&>svg]:text-info` | `#2B5F9E` / `#E8EFF8` | `#98C4FC` / `#0F243F` |

El texto del cuerpo es siempre `text-texto` (≥ 15:1 en claro y oscuro sobre los cuatro fondos).

## Card

`rounded-lg border border-borde bg-superficie` · sin sombra · cabecera `h-12 px-4 border-b` · título `text-h3 font-semibold text-marca` · cuerpo `p-4`. Claro `#FFFFFF` borde `#E5E7EB`; oscuro `#141D21` borde `#314046`.

## Badge de severidad — `components/sentinels/badge-severidad.tsx`

`h-5 gap-1.5 rounded-sm border bg-superficie px-1.5 text-meta font-medium` + `border-<sev> text-<sev>`; muescas `bg-current` / `bg-muesca-vacia`.

| Nivel | Muescas | Claro | Oscuro |
|---|---|---|---|
| Crítica | 4 | `#DC2626` (4.83) | `#F97066` (6.14) |
| Alta | 3 | `#C2410C` (5.18) | `#F97A51` (6.46) |
| Media | 2 | `#A16207` (4.92) | `#D59651` (6.77) |
| Baja | 1 | `#4A6170` (6.49) | `#B0C4D2` (9.51) |

## Badge [IA] y sello de procedencia

`h-5 rounded-sm px-1.5 text-meta font-medium` · `[IA]` en `font-mono`. Junto: `gemini-3.5-flash-lite` en `font-mono text-codigo text-texto-terciario`.

| Estado | Clase | Claro | Oscuro |
|---|---|---|---|
| validada | `border border-solid border-exito text-exito bg-superficie` | `#1F7A4D` | `#69B88A` |
| sin validar | `border border-dashed border-aviso text-aviso bg-superficie` | `#8A5A12` | `#EBB57D` |
| descartada | `border border-dashed border-borde-control text-texto-suave bg-superficie-suave line-through` | `#667085` | `#87989F` |
| sin explicación | `text-texto-suave` sin borde: `[IA] —` | `#667085` | `#87989F` |

Sello: `inline-flex items-center gap-2 font-mono text-codigo text-texto-terciario` + marca 2×12 `bg-marca` (regla) o `border-l-2 border-dashed border-aviso` (IA).

## Estado de dominio — `components/sentinels/estado.tsx` (nuevo)

`inline-flex items-center gap-1.5 h-5 text-meta font-medium` + ícono lucide 14 + texto. Sin caja (la caja es de la severidad). Tokens en `sistema.md` §7.

```tsx
const estados = {
  "en-cola":      { icono: Clock,        clase: "text-texto-terciario", texto: "En cola" },
  analizando:     { icono: LoaderCircle, clase: "text-info",            texto: "Analizando…", gira: true },
  terminado:      { icono: CircleCheck,  clase: "text-exito",           texto: "Terminado" },
  "con-errores":  { icono: CircleAlert,  clase: "text-aviso",           texto: "Con errores" },
  cancelado:      { icono: CircleSlash,  clase: "text-texto-terciario", texto: "Cancelado" },
  "sin-aceptar":  { icono: ShieldQuestion, clase: "text-texto-terciario", texto: "IA sin aceptar" },
  aceptada:       { icono: ShieldCheck,  clase: "text-exito",           texto: "IA aceptada" },
  revocada:       { icono: ShieldOff,    clase: "text-texto-terciario", texto: "IA revocada" },
  aceptado:       { icono: FileCheck,    clase: "text-exito",           texto: "Aceptado" },
  "no-analizado": { icono: FileMinus,    clase: "text-aviso",           texto: "No analizado" },
  rechazado:      { icono: FileX,        clase: "text-error",           texto: "Rechazado" }, // + motivo en text-texto-secundario
} as const;
```
`analizando` gira con `motion-safe:animate-spin`; con movimiento reducido queda quieto. `aria-live="polite"` en el contenedor del estado de análisis.

## Primitivas de maquetación (SP6-A12)

Para evitar desbordamientos de página y estandarizar el layout de las pantallas con sesión:

### PaginaApp — `components/sentinels/pagina-app.tsx`
Contenedor principal para todas las vistas con sesión (`web/src/app/**/page.tsx`). Controla el ancho máximo estándar, centrado horizontal y relleno adaptativo:
- `ancho="lista"`: `max-w-[768px]` (ajustes, pantallas compactas).
- `ancho="formulario"`: `max-w-[1024px]` (predeterminado; proyectos, carga de código, contexto).
- `ancho="tablero"`: `max-w-[1152px]` (tablero de hallazgos y análisis).

### ListaDetalle — `components/sentinels/lista-detalle.tsx`
Disposición maestra/detalle para pantallas densas. En escritorio divide el espacio en dos columnas `minmax(0, 2fr)` y `minmax(0, 1fr)` con protección estricta contra desbordamientos. En móvil apila los elementos en una sola columna fluida.

---

## Table (densa)

Igual que v1: fila `h-8 border-b hover:bg-superficie-suave data-[state=selected]:bg-acento-suave`, cabecera `sticky top-0 bg-superficie-suave`, `title` con el texto completo en toda celda que trunca, anchos en el `<th>` (no `<colgroup>`).

| Estado | Claro | Oscuro |
|---|---|---|
| Fila | `#FFFFFF` · separador `#E5E7EB` | `#141D21` · separador `#314046` |
| Hover | `#F9FAFB` | `#1B262A` |
| Seleccionada | `#F0FDFA` | `#032820` |
| Cabecera | `#F9FAFB` · texto `#475467` (7.36) | `#1B262A` · texto `#9CAAB0` (6.48) |

Datos: vacío (Empty) · cargando (Skeleton 32 px) · error (Alert + «Reintentar») · dato largo (truncado + `title`).

## Tabs

`TabsTrigger`: `h-9 px-3 text-cuerpo font-medium text-texto-terciario border-b-2 border-transparent -mb-px hover:text-texto data-[state=active]:text-marca data-[state=active]:font-semibold data-[state=active]:border-acento-fuerte`. Barra activa: claro `#0B7A66`, oscuro `#4BD6BA`; texto activo claro `#123C4A`, oscuro `#B9CED5`.

## Dialog / AlertDialog

Overlay `bg-velo` (claro `#111827` 48 %, oscuro `#000` 64 %). Contenido `w-[440px] rounded-lg bg-superficie-elevada p-6 shadow-capa` → claro: blanco + sombra; **oscuro: `#233035` (+11 % sobre el lienzo) + anillo 1 px `rgb(255 255 255 / .10)`, sin sombra**. Entrada 220 ms `ease-salida` opacidad + `scale(.97)`; salida 150 ms.

- **Borrar proyecto** (AlertDialog): «¿Borrar «punto-de-venta»?» · «Se borran el proyecto, su código cargado y sus 3 análisis con 47 hallazgos. No se puede deshacer.» · «Cancelar» (recibe el foco) · «Borrar proyecto» (destructivo).
- **Aceptación de IA** (Dialog): «¿Enviar fragmentos de tu código a Gemini?» · proveedor Google Gemini 3.5 Flash-Lite · uso de datos · enmascarado · alcance · «Usar solo análisis estático» (foco inicial) · «Aceptar y explicar».

## Skeleton · Empty · Toast

- **Skeleton**: `rounded-sm bg-borde`, estático. Claro `#E5E7EB`, oscuro `#314046`.
- **Empty**: ícono 20 en círculo 40 `bg-superficie-suave text-texto-terciario` · título 17/600 · texto `text-texto-suave` · una acción.
- **Toast** (Sonner): `bg-superficie-elevada border border-borde shadow-capa`; en oscuro superficie elevada + anillo.

## Barra superior y selector de modo

`<header className="h-12 bg-(--barra-fondo) text-(--barra-texto) oscuro:border-b oscuro:border-borde">` — es el único `oscuro:` del sistema: el borde inferior que separa la barra (`#123C4A`, igual en los dos modos) del lienzo oscuro (1.56:1). Migas `text-(--barra-texto-suave)`; foco `outline-(--barra-foco)`.

Selector «Claro · Oscuro · Sistema» dentro del menú del usuario:
```tsx
"use client";
import { useTheme } from "next-themes";
import { Sun, Moon, Monitor } from "lucide-react";
import { DropdownMenuLabel, DropdownMenuRadioGroup, DropdownMenuRadioItem } from "@/components/ui/dropdown-menu";

export function SelectorTema() {
  const { theme, setTheme } = useTheme();
  return (
    <>
      <DropdownMenuLabel className="text-meta text-texto-terciario">Tema</DropdownMenuLabel>
      <DropdownMenuRadioGroup value={theme ?? "system"} onValueChange={setTheme}>
        <DropdownMenuRadioItem value="light"><Sun aria-hidden />Claro</DropdownMenuRadioItem>
        <DropdownMenuRadioItem value="dark"><Moon aria-hidden />Oscuro</DropdownMenuRadioItem>
        <DropdownMenuRadioItem value="system"><Monitor aria-hidden />Sistema</DropdownMenuRadioItem>
      </DropdownMenuRadioGroup>
    </>
  );
}
```
Vive dentro de un menú que solo se abre en el cliente, así que no necesita la guarda `mounted` contra el desajuste de hidratación.

## Bloque de código — `components/sentinels/bloque-codigo.tsx`

`rounded-md bg-codigo-fondo ring-1 ring-codigo-borde font-mono text-codigo text-codigo-texto` · margen de números `text-codigo-numero` · línea del hallazgo `bg-codigo-linea-resaltada` con marca izquierda de 2 px del color de la severidad · diff `text-codigo-borrado` / `text-codigo-agregado` **siempre con `−`/`+` al inicio**. Claro: `#111827`, anillo invisible. Oscuro: `#070D10` (más oscuro que el lienzo) + anillo `#6D7F86` (4.10).

## Gráficas — `components/sentinels/grafica-*.tsx`

Barras y líneas en SVG propio o con la librería que decida el ADR (no se elige aquí). Colores por clase `fill-grafica-1`, `stroke-grafica-1`… Severidad: `fill-critica` etc. con el texto del nivel. Eje y etiquetas `text-meta fill-texto-terciario`; rejilla `stroke-borde`.
