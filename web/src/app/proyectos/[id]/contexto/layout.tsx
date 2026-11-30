import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Contexto del proyecto",
  description: "Revisa los elementos del contexto procesado y la aceptación para usar IA.",
};

export default function ContextoLayout({ children }: { children: ReactNode }) {
  return children;
}
