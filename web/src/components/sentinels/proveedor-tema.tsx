"use client";

import type { ReactNode } from "react";
import { ThemeProvider } from "next-themes";
import { TooltipProvider } from "@/components/ui/tooltip";

// Modo claro/oscuro (design/sistema.md §4 «Elegir el modo» y §5; ADR-0008).
// next-themes pone data-tema="claro" | "oscuro" en <html> con un script en línea
// antes del primer pintado, recuerda la elección en localStorage (sentinels-tema) y
// en «Sistema» sigue prefers-color-scheme.
const VALORES = { light: "claro", dark: "oscuro" };

// Puente (S013-P2): el script previo al pintado de next-themes 0.4.6 solo aplica
// `value` cuando attribute="class"; con data-tema escribe la clave interna
// ("dark"/"light") y la traduce hasta hidratar, así que el modo oscuro se pintaba en
// claro mientras tanto. Este script corre justo después del suyo, antes de pintar el
// contenido, y hace la misma traducción. Si next-themes lo corrige, se borra.
const PUENTE = `(function(){try{var d=document.documentElement,m=${JSON.stringify(VALORES)},t=d.getAttribute("data-tema");if(m[t])d.setAttribute("data-tema",m[t]);}catch(e){}})();`;

export function ProveedorTema({ children }: { children: ReactNode }) {
  return (
    <ThemeProvider
      attribute="data-tema"
      value={VALORES}
      defaultTheme="system"
      enableSystem
      storageKey="sentinels-tema"
      disableTransitionOnChange
    >
      <script suppressHydrationWarning dangerouslySetInnerHTML={{ __html: PUENTE }} />
      <TooltipProvider>{children}</TooltipProvider>
    </ThemeProvider>
  );
}
