import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Tablero de hallazgos",
  description: "Consulta los hallazgos, filtros y detalles del análisis de un proyecto.",
};

export default function AnalisisLayout({ children }: { children: ReactNode }) {
  return children;
}
