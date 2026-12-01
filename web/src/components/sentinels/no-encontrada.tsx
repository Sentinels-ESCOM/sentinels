"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { FileText } from "lucide-react";
import { Button } from "@/components/ui/button";
import { BarraPublica } from "@/components/sentinels/barra-publica";
import { Pie } from "@/components/sentinels/pie";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

// Página no encontrada (SP8-A31, design/pantallas/sp08 §8). La sesión se mira en el navegador,
// igual que marco-sesion.tsx: si not-found leyera las cookies en el servidor, todas las rutas de
// la web dejarían de ser estáticas (medido en el build de S033-P3). Con sesión, la barra y el pie
// los pone el marco de sesión; sin sesión, aquí se pintan la barra pública y el pie.
type Sesion = "desconocida" | "con" | "sin";

export function ContenidoNoEncontrada({ conSesion }: { conSesion: boolean }) {
  return (
    <main className="flex flex-1 items-center justify-center px-6 py-12">
      <div className="flex max-w-[440px] flex-col items-center gap-3 text-center">
        <FileText aria-hidden className="size-10 stroke-[1.75] text-texto-terciario" />
        <p className="font-mono text-meta text-texto-terciario">Error 404</p>
        <h1 className="text-h1 font-semibold text-marca">No encontramos esta página</h1>
        <p className="text-texto-secundario">Puede que el proyecto se haya borrado o que el enlace esté incompleto.</p>
        <div className="mt-2 flex flex-wrap justify-center gap-2">
          <Button asChild variant="primario">
            <Link href={conSesion ? "/inicio" : "/"}>Ir al inicio</Link>
          </Button>
          <Button asChild variant="secundario" className="text-texto">
            <Link href="/proyectos">Ver proyectos</Link>
          </Button>
        </div>
      </div>
    </main>
  );
}

export function NoEncontrada() {
  const [sesion, setSesion] = useState<Sesion>("desconocida");

  useEffect(() => {
    let activo = true;
    void createSupabaseBrowserClient()
      .auth.getSession()
      .then(({ data }) => {
        if (activo) setSesion(data.session ? "con" : "sin");
      })
      .catch(() => {
        if (activo) setSesion("sin");
      });
    return () => {
      activo = false;
    };
  }, []);

  if (sesion === "sin") {
    return (
      <div className="flex min-h-dvh flex-col bg-fondo">
        <BarraPublica />
        <ContenidoNoEncontrada conSesion={false} />
        <Pie />
      </div>
    );
  }
  return (
    <div className="flex min-h-[60dvh] flex-col">
      <ContenidoNoEncontrada conSesion={sesion === "con"} />
    </div>
  );
}
