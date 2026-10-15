import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"
import { Slot } from "radix-ui"

// Badge base del sistema: 20 px, radio 4, 12/500 (design/sistema.md §11). La
// severidad y la procedencia de IA tienen su propio componente en
// components/sentinels/ (badge-severidad, badge-ia); este cubre etiquetas neutras.
const badgeVariants = cva(
  "inline-flex h-5 w-fit shrink-0 items-center justify-center gap-1.5 overflow-hidden rounded-sm border px-1.5 text-meta font-medium whitespace-nowrap [&>svg]:pointer-events-none [&>svg]:size-3.5 [&>svg]:stroke-[1.75]",
  {
    variants: {
      variant: {
        neutro: "border-borde bg-superficie text-texto-secundario",
        marca: "border-transparent bg-marca-suave text-marca",
        contorno: "border-borde-control bg-transparent text-texto",
      },
    },
    defaultVariants: {
      variant: "neutro",
    },
  }
)

function Badge({
  className,
  variant = "neutro",
  asChild = false,
  ...props
}: React.ComponentProps<"span"> &
  VariantProps<typeof badgeVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot.Root : "span"

  return (
    <Comp
      data-slot="badge"
      data-variant={variant}
      className={cn(badgeVariants({ variant }), className)}
      {...props}
    />
  )
}

export { Badge, badgeVariants }
