import * as React from "react";
import { cn } from "@/lib/utils";

export type AnchoPagina = "lista" | "formulario" | "tablero";

const ANCHOS: Record<AnchoPagina, string> = {
  lista: "max-w-[768px]",
  formulario: "max-w-[1024px]",
  tablero: "max-w-[1152px]",
};

export interface PaginaAppProps extends React.HTMLAttributes<HTMLDivElement> {
  ancho?: AnchoPagina;
  children: React.ReactNode;
}

/**
 * PaginaApp: Primitiva canónica para contenedores de páginas con sesión (SP6-A12).
 * Fija tres anchos estándar (lista: 768px, formulario: 1024px, tablero: 1152px),
 * centrado horizontal y relleno lateral adaptativo para evitar desbordamientos.
 */
export function PaginaApp({
  ancho = "formulario",
  className,
  children,
  ...props
}: PaginaAppProps) {
  return (
    <div
      className={cn(
        "mx-auto w-full px-4 sm:px-6 md:px-8 py-6 space-y-6",
        ANCHOS[ancho],
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
}
