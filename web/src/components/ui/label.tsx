"use client"

import * as React from "react"
import { cn } from "@/lib/utils"
import { Label as LabelPrimitive } from "radix-ui"

// Etiqueta de campo: text-cuerpo font-medium text-texto-secundario (componentes.md § Input / Field).
function Label({
  className,
  ...props
}: React.ComponentProps<typeof LabelPrimitive.Root>) {
  return (
    <LabelPrimitive.Root
      data-slot="label"
      className={cn(
        "flex items-center gap-2 text-cuerpo font-medium text-texto-secundario select-none group-data-[disabled=true]:pointer-events-none peer-disabled:cursor-not-allowed peer-disabled:text-texto-suave",
        className
      )}
      {...props}
    />
  )
}

export { Label }
