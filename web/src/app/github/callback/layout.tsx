import type { Metadata } from "next";
import type { ReactNode } from "react";

export const metadata: Metadata = {
  title: "Conectar GitHub",
  description: "Finaliza la conexión con GitHub y regresa al proyecto.",
};

export default function GithubCallbackLayout({ children }: { children: ReactNode }) {
  return children;
}
