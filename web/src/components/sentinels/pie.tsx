"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";
import { consultarEstadoServicio, VERSION_WEB } from "@/lib/estado-servicio";

// Pie (design/pantallas/sp08 §9): equipo, versión de la web y del motor (de la API, nunca
// tecleada) y enlaces. «Cómo se usa» y «Privacidad» no existen todavía: van deshabilitados con
// «Próximamente», no se inventan (misma regla que los accesos del inicio, §6).
export const TEXTO_EQUIPO = "Sentinels · ESCOM-IPN · Ingeniería de Software para Sistemas Inteligentes";

export function textoVersiones(web: string | null, motor: string | null): string {
  const partes = [];
  if (web) partes.push(`web ${web}`);
  if (motor) partes.push(`motor ${motor}`);
  return partes.join(" · ");
}

export function EnlaceProximamente({ children, className }: { children: string; className?: string }) {
  return (
    <span
      aria-disabled="true"
      title="Próximamente"
      className={cn("cursor-not-allowed text-texto-terciario", className)}
    >
      {children} <span className="text-meta">(próximamente)</span>
    </span>
  );
}

export function ContenidoPie({ motor, conSesion = false }: { motor: string | null; conSesion?: boolean }) {
  const versiones = textoVersiones(VERSION_WEB, motor);
  return (
    <footer className="border-t border-borde bg-superficie print:hidden">
      <div className="mx-auto flex max-w-[1240px] flex-wrap items-center gap-x-6 gap-y-2 px-6 py-4 text-meta text-texto-terciario">
        <span>{TEXTO_EQUIPO}</span>
        {versiones ? <span className="font-mono">{versiones}</span> : null}
        <nav aria-label="Pie" className="flex flex-wrap gap-4 sm:ml-auto">
          <EnlaceProximamente>Cómo se usa</EnlaceProximamente>
          {/* Con sesión, «/» redirige al inicio: «Qué revisa» no tendría a dónde ir (auditoría P3). */}
          {conSesion ? (
            <EnlaceProximamente>Qué revisa</EnlaceProximamente>
          ) : (
            <Link href="/#que-revisa" className="text-texto-suave underline hover:text-texto">
              Qué revisa
            </Link>
          )}
          <EnlaceProximamente>Privacidad</EnlaceProximamente>
        </nav>
      </div>
    </footer>
  );
}

export function Pie({ conSesion = false }: { conSesion?: boolean }) {
  const [motor, setMotor] = useState<string | null>(null);

  useEffect(() => {
    const control = new AbortController();
    void consultarEstadoServicio(control.signal).then((estado) => {
      if (!control.signal.aborted) setMotor(estado?.motor ?? null);
    });
    return () => control.abort();
  }, []);

  return <ContenidoPie motor={motor} conSesion={conSesion} />;
}
