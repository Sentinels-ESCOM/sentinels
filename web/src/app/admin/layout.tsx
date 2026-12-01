import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Administración",
  description: "Configura la cuota de consultas de IA, las reglas activas y el modelo.",
};

export default function AdministracionLayout({ children }: { children: ReactNode }) {
  return children;
}
