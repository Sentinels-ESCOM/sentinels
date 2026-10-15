import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"
import { Slot } from "radix-ui"

// design/componentes.md § Button. El modo (claro/oscuro) lo resuelven los tokens:
// ninguna variante lleva variantes de modo.
const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md border text-cuerpo font-medium " +
    "transition-[background-color,border-color,color] duration-(--duracion-rapida) ease-marca " +
    "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco " +
    "disabled:pointer-events-none disabled:bg-superficie-suave disabled:text-texto-suave disabled:border-borde " +
    "aria-busy:cursor-progress [&_svg]:size-4 [&_svg]:shrink-0 [&_svg]:stroke-[1.75] " +
    "[@media(hover:hover)]:active:scale-[.98]",
  {
    variants: {
      variant: {
        primario:
          "bg-(--boton-primario-fondo) text-(--boton-primario-texto) border-(--boton-primario-borde) hover:bg-(--boton-primario-fondo-hover) active:bg-(--boton-primario-fondo-activo)",
        secundario:
          "bg-superficie text-marca border-borde-control hover:bg-superficie-suave active:bg-marca-suave",
        fantasma:
          "bg-transparent text-marca border-transparent hover:bg-superficie-suave active:bg-marca-suave",
        destructivo:
          "bg-(--boton-destructivo-fondo) text-(--boton-destructivo-texto) border-(--boton-destructivo-fondo) hover:bg-(--boton-destructivo-fondo-hover) active:bg-(--boton-destructivo-fondo-activo)",
      },
      size: {
        md: "h-9 px-4",
        sm: "h-7 px-3",
        cuenta: "h-10 w-full px-4 text-cuerpo-cuenta",
        icono: "size-9",
      },
    },
    defaultVariants: {
      variant: "secundario",
      size: "md",
    },
  }
)

function Button({
  className,
  variant = "secundario",
  size = "md",
  asChild = false,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot.Root : "button"

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      data-size={size}
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  )
}

export { Button, buttonVariants }
