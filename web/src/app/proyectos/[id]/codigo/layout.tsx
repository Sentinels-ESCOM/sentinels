import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Código del proyecto",
  description: "Consulta y edita los archivos, hallazgos y versiones del código del proyecto.",
};

export default function CodigoLayout({ children }: { children: ReactNode }) {
  return children;
}
