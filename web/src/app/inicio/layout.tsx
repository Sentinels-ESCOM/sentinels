import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Inicio",
  description: "Consulta el resumen de tu cuenta en Sentinels.",
};

export default function InicioLayout({ children }: { children: ReactNode }) {
  return children;
}
