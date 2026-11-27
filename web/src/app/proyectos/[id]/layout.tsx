import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Proyecto",
  description: "Carga código Python y contexto para analizarlo con Sentinels.",
};

export default function ProyectoLayout({ children }: { children: ReactNode }) {
  return children;
}
