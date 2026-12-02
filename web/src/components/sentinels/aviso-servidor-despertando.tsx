"use client";

import { useEffect, useReducer } from "react";
import { Moon } from "lucide-react";
import { leerAvisoDespertando, suscribirDespertando } from "@/lib/estado-despertando";
import { TEXTO_DESPERTANDO } from "@/lib/servidor-dormido";

// S043-P3: aviso global y discreto de «el servidor está despertando». Sale en cualquier pantalla de
// la app cuando la primera petición de la sesión pasa de 5 s, con un contador de segundos, y se
// quita solo en cuanto la API contesta. Si la pantalla ya muestra su propio aviso (Inicio,
// Proyectos…), este se calla para que no salgan dos (lib/estado-despertando.ts).

/** El texto del aviso; aparte para probarlo sin navegador. */
export function TextoAvisoDespertando({ segundos }: { segundos: number }) {
  return (
    <div
      role="status"
      aria-live="polite"
      className="pointer-events-none fixed inset-x-0 top-14 z-40 flex justify-center px-4"
    >
      <p className="pointer-events-auto flex max-w-[640px] items-start gap-2 rounded-lg border border-borde bg-superficie-elevada px-3 py-2 text-meta text-texto shadow-capa">
        <Moon aria-hidden className="mt-0.5 size-4 shrink-0 stroke-[1.75] text-texto-terciario" />
        <span>
          {TEXTO_DESPERTANDO}{" "}
          <span className="font-mono tabular-nums text-texto-secundario">{segundos} s</span>
        </span>
      </p>
    </div>
  );
}

export function AvisoServidorDespertando() {
  const [, redibujar] = useReducer((n: number) => n + 1, 0);

  useEffect(() => {
    const dejar = suscribirDespertando(redibujar);
    const reloj = setInterval(redibujar, 1000); // el contador de segundos
    return () => {
      dejar();
      clearInterval(reloj);
    };
  }, []);

  const aviso = leerAvisoDespertando(Date.now());
  return aviso.visible ? <TextoAvisoDespertando segundos={aviso.segundos} /> : null;
}
