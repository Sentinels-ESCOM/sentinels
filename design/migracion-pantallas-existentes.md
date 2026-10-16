# Migración de las pantallas que ya existen

`web/src/components/…/auth-form.tsx` y `password-recovery-form.tsx`. **No se rediseñan**: misma estructura, mismos textos, misma lógica de Supabase. Solo se cambian clases por componentes o tokens. Requiere el ADR-0008 aplicado (shadcn + `globals.css` nuevo).

**v2 (modo oscuro):** la tabla de abajo no cambia; las pantallas quedan listas para oscuro **sin ninguna clase extra**, porque todo lo que usan son semánticos. Tres ajustes respecto a la v1:
- #13: el botón usa `variant="primario"` (ya no hay `text-marca` a mano). En oscuro el texto pasa solo a `#082029`.
- #11: el Alert de error sale de `Alert estado="error"`; en oscuro es `#FDA79C` sobre `#4A0204`.
- No agregar `dark:` ni `oscuro:` en estos archivos. `grep -n "dark:\|oscuro:" auth-form.tsx password-recovery-form.tsx` → 0.

Imports nuevos en los dos archivos:
```tsx
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CircleX, CircleCheck, Info, Loader2 } from "lucide-react";
```

## Tabla de cambios (aplica igual a los 3 formularios: AuthForm, PasswordRecoveryRequestForm, PasswordUpdateForm)

| # | Elemento | Clase actual | Cambia a | Por qué |
|---|---|---|---|---|
| 1 | `<main>` | `min-h-screen … px-6 py-12` | `min-h-dvh … px-4 py-12` | `h-screen`/`min-h-screen` falla en móvil con la barra del navegador |
| 2 | `<main>` | `items-center justify-center` | `flex-col items-center justify-center gap-6` | el logotipo sale de la tarjeta y queda arriba (ver #4) |
| 3 | `<section>` | `rounded-2xl … p-8 shadow-xl` | `rounded-lg border border-borde bg-superficie p-8` (sin sombra) | radio de tarjeta = 12; profundidad solo bordes |
| 4 | Link «Sentinels» | dentro de la tarjeta, `text-sm font-semibold text-marca underline` | fuera, encima de la tarjeta: `text-cuerpo font-semibold text-marca no-underline` | marca como encabezado, no como enlace subrayado dentro del formulario |
| 5 | `<h1>` | `mt-6 text-3xl font-semibold tracking-tight` | `text-h1-cuenta font-semibold text-marca` (sin `mt-6` si #4 aplica) | rampa Consumo 25/32; títulos en `marca` (convenciones §8) |
| 6 | Subtítulo `<p>` | `mt-2 text-sm text-texto-suave` | `mt-2 text-cuerpo text-texto-suave` | 14 de la rampa; `texto-suave` sobre `superficie` = 4.97 ✓ |
| 7 | `<form>` | `mt-8 space-y-5` | `mt-6 grid gap-5` | `gap` en vez de `space-*` |
| 8 | `<label>` que envuelve el input | `block text-sm font-medium text-texto` + input dentro | `<div className="grid gap-2"><Label htmlFor="correo" className="text-cuerpo font-medium text-texto-secundario">Correo electrónico</Label><Input id="correo" … /></div>` | Label + Input de shadcn; `id`/`htmlFor` explícitos |
| 9 | `<input>` | `mt-2 w-full rounded-lg border border-borde bg-superficie px-3 py-2.5 text-texto outline-none focus:border-acento focus:ring-2 focus:ring-acento` | `<Input className="h-10 text-cuerpo-cuenta" />` | `borde` (1.24:1) no cumple 3:1 en un control → `borde-control` (3.50); `ring-acento` (2.15) → `foco` (5.26); `outline-none` desaparece |
| 10 | Input de correo | — | añadir `spellCheck={false}` | correos |
| 11 | `<p role="alert">` del error | `rounded-lg border border-critica bg-superficie-suave … text-critica` | `<Alert estado="error" role="alert"><CircleX aria-hidden /><AlertDescription>{error}</AlertDescription></Alert>` | `critica` es severidad de hallazgo, no error del sistema; se usa el par `error`/`error-suave` |
| 12 | `<p role="status">` del mensaje | `rounded-lg border border-acento bg-acento-suave … text-marca` | Registro y «Tu contraseña se actualizó…»: `<Alert estado="exito" role="status"><CircleCheck aria-hidden />…</Alert>` · «Si el correo está registrado…»: `estado="info"` con `<Info />` | el acento es para acción, no para estado; el mensaje de recuperación no confirma que exista la cuenta, por eso es info y no éxito |
| 13 | `<button type="submit">` | `w-full rounded-lg bg-acento px-4 py-2.5 font-semibold text-marca transition … hover:brightness-95 disabled:… opacity-60` | `<Button type="submit" variant="primario" size="cuenta" disabled={isSubmitting} aria-busy={isSubmitting}>{isSubmitting && <Loader2 className="animate-spin" aria-hidden />}…</Button>` | `brightness-95` no es token → `acento-hover`; `opacity-60` baja el contraste sin control → estado deshabilitado del sistema; `transition` sin propiedad → solo color |
| 14 | Texto del botón cargando | `"Procesando…"` | Entrar: `"Entrando…"` · Crear cuenta: `"Creando cuenta…"` · Enviar enlace: `"Enviando enlace…"` · Actualizar contraseña: `"Actualizando…"` | la acción conserva su nombre durante la carga (base §9) |
| 15 | Links (`¿Olvidaste tu contraseña?`, `Regístrate`, `Volver a iniciar sesión`…) | `font-medium text-marca underline underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento` | `font-medium` (el resto lo da `a` en `@layer base`: `marca`, subrayado, offset 4, hover `marca-hover`, foco `foco`) | se quita la cadena repetida 7 veces; `ring-acento` no cumple |
| 16 | `<p className="mt-6 text-sm text-texto-suave">` (¿Ya tienes cuenta?) | `text-sm` | `text-cuerpo` | token |

## Solo en `password-recovery-form.tsx`
- `PasswordUpdateForm`, rama `!isRecoverySession`: el `<p role="alert">` con `INVALID_RECOVERY_LINK_MESSAGE` → `Alert estado="error"` (#11), y el link «Solicitar otro enlace» pasa a `<Button asChild variant="secundario" size="cuenta"><Link href="/recuperar">Solicitar otro enlace</Link></Button>` porque es la única salida de esa vista.
- Input «Nueva contraseña»: añadir `aria-describedby` hacia el error si `weak_password`, y mostrar `WEAK_PASSWORD_MESSAGE` **debajo del campo** (error de campo, 12/500 `error`) en vez de en el Alert general; los demás errores siguen en Alert.

## Solo en `auth-form.tsx`
- `weak_password` en registro: igual que arriba, debajo del campo de contraseña.
- `invalid_credentials` («Correo o contraseña incorrectos, intenta de nuevo.»): sigue en Alert (no se sabe cuál campo falla).

## Textos
Ningún texto cambia salvo los de cargando (#14). Todo lo demás se conserva literal.

## Comprobación
`grep -nE "rounded-2xl|shadow-xl|ring-acento|border-critica|brightness-95|opacity-60|min-h-screen|text-sm|text-3xl" auth-form.tsx password-recovery-form.tsx` → 0 líneas.
