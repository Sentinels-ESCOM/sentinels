import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Reglas de negocio",
  description: "Consulta las reglas del contexto y prueba una regla contra el código.",
};

export default function ReglasLayout({ children }: { children: ReactNode }) {
  return children;
}
