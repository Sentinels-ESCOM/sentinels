import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Ajustes",
  description: "Configura el tema y el modelo de IA preferido.",
};

export default function AjustesLayout({ children }: { children: ReactNode }) {
  return children;
}
