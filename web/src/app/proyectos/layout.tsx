import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Proyectos",
  description: "Crea y administra tus proyectos de código Python.",
};

export default function ProyectosLayout({ children }: { children: ReactNode }) {
  return children;
}
