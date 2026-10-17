import * as React from "react"
import { cn } from "@/lib/utils"

// Mismo trato que Input (design/componentes.md § Input / Field), en varias líneas.
function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
  return (
    <textarea
      data-slot="textarea"
      className={cn(
        "flex field-sizing-content min-h-16 w-full rounded-md border border-borde-control bg-superficie px-3 py-2 text-cuerpo text-texto",
        "placeholder:text-texto-suave",
        "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco",
        "aria-invalid:border-error",
        "disabled:cursor-not-allowed disabled:bg-superficie-suave disabled:text-texto-suave disabled:border-borde",
        className
      )}
      {...props}
    />
  )
}

export { Textarea }
