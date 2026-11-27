"use client";

import { ProveedorTema } from "@/components/sentinels/proveedor-tema";
import { PantallaError } from "@/components/sentinels/pantalla-error";
import "./globals.css";

type GlobalErrorBoundaryProps = {
  error: Error & { digest?: string };
  reset: () => void;
};

export default function GlobalErrorBoundary({ reset }: GlobalErrorBoundaryProps) {
  return (
    <html lang="es-MX" suppressHydrationWarning>
      <body>
        <ProveedorTema>
          <PantallaError reset={reset} navegacionCompleta />
        </ProveedorTema>
      </body>
    </html>
  );
}
