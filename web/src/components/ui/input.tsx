import * as React from "react"
import { cn } from "@/lib/utils"

// design/componentes.md § Input / Field.
function Input({ className, type, ...props }: React.ComponentProps<"input">) {
  return (
    <input
      type={type}
      data-slot="input"
      className={cn(
        "h-9 w-full min-w-0 rounded-md border border-borde-control bg-superficie px-3 text-cuerpo text-texto",
        "placeholder:text-texto-suave selection:bg-acento-suave",
        "file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-cuerpo file:font-medium file:text-texto",
        "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco",
        "aria-invalid:border-error",
        "disabled:cursor-not-allowed disabled:bg-superficie-suave disabled:text-texto-suave disabled:border-borde",
        className
      )}
      {...props}
    />
  )
}

export { Input }
