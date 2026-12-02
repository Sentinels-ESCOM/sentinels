import type { Metadata } from "next";
import type { ReactNode } from "react";
import { IBM_Plex_Sans, IBM_Plex_Mono } from "next/font/google";
import { ProveedorTema } from "@/components/sentinels/proveedor-tema";
import { MarcoSesion, PieSesion } from "@/components/sentinels/marco-sesion";
import { AvisoServidorDespertando } from "@/components/sentinels/aviso-servidor-despertando";
import { Toaster } from "@/components/ui/sonner";
import "./globals.css";
import "./movimiento.css";

// design/sistema.md §3 y §5: IBM Plex Sans (interfaz) e IBM Plex Mono (código),
// autoalojadas por next/font. Las variables las consume --font-sans / --font-mono de
// globals.css, que trae respaldo para no caer en Times New Roman mientras cargan.
const interfaz = IBM_Plex_Sans({
  subsets: ["latin", "latin-ext"],
  weight: ["400", "500", "600"],
  variable: "--fuente-interfaz",
  display: "swap",
});
const codigo = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--fuente-codigo",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "Sentinels",
    template: "%s · Sentinels",
  },
  description: "Analizador de código Python asistido por IA.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    // suppressHydrationWarning solo en <html>: next-themes le pone data-tema antes
    // de hidratar.
    <html lang="es-MX" className={`${interfaz.variable} ${codigo.variable}`} suppressHydrationWarning>
      <body>
        <ProveedorTema>
          <MarcoSesion />
          <AvisoServidorDespertando />
          {children}
          <PieSesion />
          <Toaster />
        </ProveedorTema>
      </body>
    </html>
  );
}
