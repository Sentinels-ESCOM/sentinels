import { cn } from "@/lib/utils"

// Estático, sin pulso (design/sistema.md §10 y §12.10): rounded-sm bg-borde.
function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="skeleton"
      aria-hidden="true"
      className={cn("rounded-sm bg-borde", className)}
      {...props}
    />
  )
}

export { Skeleton }
