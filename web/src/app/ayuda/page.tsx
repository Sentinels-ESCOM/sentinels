import type { Metadata } from "next";
import Link from "next/link";
import { PaginaApp } from "@/components/sentinels/pagina-app";
import { LIMITES, PASOS } from "@/lib/ayuda";

// S043-P2: «Cómo se usa Sentinels». Página estática; sin sesión también se puede leer.
// Los pasos son los del flujo real y los límites los de la API (ADR-0006, ADR-0003, RN-04).
export const metadata: Metadata = {
  title: "Cómo se usa",
  description: "Los cinco pasos para analizar un proyecto Python con Sentinels y sus límites.",
};

export default function PaginaAyuda() {
  return (
    <main className="min-h-screen bg-fondo text-texto font-sans">
      <PaginaApp ancho="lista">
        <header className="border-b border-borde pb-4">
          <h1 className="text-h1 font-semibold text-marca">Cómo se usa Sentinels</h1>
          <p className="mt-1 text-cuerpo text-texto-secundario">
            Cinco pasos desde el código hasta una propuesta de corrección.
          </p>
        </header>

        <ol className="grid gap-3" aria-label="Pasos">
          {PASOS.map((paso, indice) => (
            <li key={paso.titulo} className="flex gap-4 rounded-xl border border-borde bg-superficie p-4">
              <span
                aria-hidden
                className="flex size-8 shrink-0 items-center justify-center rounded-full bg-marca-suave font-semibold text-marca tabular-nums"
              >
                {indice + 1}
              </span>
              <div className="min-w-0">
                <h2 className="text-h3 font-semibold text-texto">{paso.titulo}</h2>
                <p className="text-cuerpo text-texto-secundario">{paso.texto}</p>
              </div>
            </li>
          ))}
        </ol>

        <section aria-labelledby="titulo-limites" className="rounded-xl border border-borde bg-superficie p-4">
          <h2 id="titulo-limites" className="text-h3 font-semibold text-texto">
            Límites
          </h2>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-cuerpo text-texto-secundario">
            {LIMITES.map((limite) => (
              <li key={limite}>{limite}</li>
            ))}
          </ul>
        </section>

        <p className="text-cuerpo">
          <Link href="/proyectos" className="font-medium text-marca underline hover:text-marca-hover">
            Ir a Proyectos
          </Link>
        </p>
      </PaginaApp>
    </main>
  );
}
