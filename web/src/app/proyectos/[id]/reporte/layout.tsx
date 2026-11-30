import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Reporte de análisis",
  description: "Consulta e imprime los hallazgos del análisis del proyecto.",
};

export default function ReporteLayout({ children }: { children: ReactNode }) {
  return children;
}
