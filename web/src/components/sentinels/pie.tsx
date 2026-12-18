"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { consultarEstadoServicio, VERSION_WEB } from "@/lib/estado-servicio";

// Pie (design/pantallas/sp08 §9): equipo, versión de la web y del motor (de la API, nunca
// tecleada) y enlaces. S043-P2: «Cómo se usa» ya existe (/ayuda); lo que no existe todavía
// («Privacidad») no se muestra, ni deshabilitado.
export const TEXTO_EQUIPO = "Sentinels · ESCOM-IPN · Ingeniería de Software para Sistemas Inteligentes";

export function textoVersiones(web: string | null, motor: string | null): string {
  const partes = [];
  if (web) partes.push(`web ${web}`);
  if (motor) partes.push(`motor ${motor}`);
  return partes.join(" · ");
}

export function ContenidoPie({ motor, conSesion = false }: { motor: string | null; conSesion?: boolean }) {
  const versiones = textoVersiones(VERSION_WEB, motor);
  return (
    <footer className="border-t border-borde bg-superficie print:hidden">
      <div className="mx-auto flex max-w-[1240px] flex-wrap items-center gap-x-6 gap-y-2 px-6 py-4 text-meta text-texto-terciario">
        <span>{TEXTO_EQUIPO}</span>
        {versiones ? <span className="font-mono">{versiones}</span> : null}
        <nav aria-label="Pie" className="flex flex-wrap gap-4 sm:ml-auto">
          <Link href="/ayuda" className="text-texto-suave underline hover:text-texto">
            Cómo se usa
          </Link>
          {/* Con sesión, «/» redirige al inicio: «Qué revisa» no tendría a dónde ir (auditoría P3). Lo que
              todavía no existe («Qué revisa» con sesión, «Privacidad») se oculta, no se deshabilita (S043-P2). */}
          {conSesion ? null : (
            <Link href="/#que-revisa" className="text-texto-suave underline hover:text-texto">
              Qué revisa
            </Link>
          )}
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
