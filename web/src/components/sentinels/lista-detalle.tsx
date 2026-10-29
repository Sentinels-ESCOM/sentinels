import * as React from "react";
import { cn } from "@/lib/utils";

export interface ListaDetalleProps extends React.HTMLAttributes<HTMLDivElement> {
  lista: React.ReactNode;
  detalle: React.ReactNode;
  mostrarDetalle?: boolean;
}

/**
 * ListaDetalle: Primitiva canónica para vistas maestras/detalle (SP6-A12).
 * En escritorio acomoda dos columnas con minmax(0, …) para garantizar que el contenido
 * denso (tablas, rutas largas) nunca empuje ni desborde la ventana.
 * En teléfono apila o colapsa según corresponda.
 */
export function ListaDetalle({
  lista,
  detalle,
  mostrarDetalle = true,
  className,
  ...props
}: ListaDetalleProps) {
  return (
    <div
      className={cn(
        "grid gap-6 w-full items-start",
        mostrarDetalle
          ? "grid-cols-1 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]"
          : "grid-cols-1",
        className
      )}
      {...props}
    >
      <div className="min-w-0 w-full">{lista}</div>
      {mostrarDetalle && (
        <aside className="min-w-0 w-full lg:sticky lg:top-16">
          {detalle}
        </aside>
      )}
    </div>
  );
}
