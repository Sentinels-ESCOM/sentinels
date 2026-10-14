import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"

// design/componentes.md § Alert. El texto del cuerpo siempre es text-texto; el
// estado lo dicen el borde, el ícono y el fondo -suave.
const alertVariants = cva(
  "relative grid w-full grid-cols-[0_1fr] items-start gap-y-0.5 rounded-md border px-4 py-3 text-cuerpo text-texto has-[>svg]:grid-cols-[16px_1fr] has-[>svg]:gap-x-3 [&>svg]:size-4 [&>svg]:translate-y-0.5 [&>svg]:stroke-[1.75]",
  {
    variants: {
      estado: {
        exito: "bg-exito-suave border-exito [&>svg]:text-exito",
        aviso: "bg-aviso-suave border-aviso [&>svg]:text-aviso",
        error: "bg-error-suave border-error [&>svg]:text-error",
        info: "bg-info-suave border-info [&>svg]:text-info",
      },
    },
    defaultVariants: {
      estado: "info",
    },
  }
)

function Alert({
  className,
  estado = "info",
  role,
  ...props
}: React.ComponentProps<"div"> & VariantProps<typeof alertVariants>) {
  return (
    <div
      data-slot="alert"
      data-estado={estado}
      // Un error se anuncia de inmediato; lo demás, cuando el lector termine.
      role={role ?? (estado === "error" ? "alert" : "status")}
      className={cn(alertVariants({ estado }), className)}
      {...props}
    />
  )
}

function AlertTitle({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="alert-title"
      className={cn("col-start-2 font-semibold text-texto", className)}
      {...props}
    />
  )
}

function AlertDescription({
  className,
  ...props
}: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="alert-description"
      className={cn(
        "col-start-2 grid justify-items-start gap-1 text-cuerpo text-texto [&_p]:text-pretty",
        className
      )}
      {...props}
    />
  )
}

export { Alert, AlertTitle, AlertDescription, alertVariants }
