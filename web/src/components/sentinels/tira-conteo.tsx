"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";
import { Muescas, SEVERIDADES, type Severidad } from "@/components/sentinels/badge-severidad";

// Tira de conteo (design/sistema.md §1, el default de IA que se rechaza: nada de
// cuatro tarjetas de métrica). 40 px; cada conteo es un filtro con aria-pressed.
export type Conteos = Record<Severidad, number>;

const ORDEN: Severidad[] = ["critica", "alta", "media", "baja"];

export function TiraConteo({
  conteos,
  resumen,
  seleccion: inicial = [],
  onCambio,
  className,
}: {
  conteos: Conteos;
  /** Texto a la derecha, p. ej. «14 hallazgos · 12 reglas evaluadas». */
  resumen?: string;
  seleccion?: Severidad[];
  onCambio?: (seleccion: Severidad[]) => void;
  className?: string;
}) {
  const [seleccion, setSeleccion] = useState<Severidad[]>(inicial);

  const alternar = (nivel: Severidad) => {
    const siguiente = seleccion.includes(nivel) ? seleccion.filter((s) => s !== nivel) : [...seleccion, nivel];
    setSeleccion(siguiente);
    onCambio?.(siguiente);
  };

  return (
    <div
      role="group"
      aria-label="Filtrar por severidad"
      className={cn("flex h-10 items-center gap-1 rounded-lg border border-borde bg-superficie px-1 text-cuerpo tabular-nums", className)}
    >
      {ORDEN.map((nivel) => {
        const activa = seleccion.includes(nivel);
        const s = SEVERIDADES[nivel];
        return (
          <button
            key={nivel}
            type="button"
            aria-pressed={activa}
            onClick={() => alternar(nivel)}
            className={cn(
              // Sin transición: la tira de conteo no se anima (sistema.md §10).
              "inline-flex h-8 items-center gap-2 rounded-md border px-2.5 text-texto",
              "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco",
              activa ? "border-acento-fuerte bg-acento-suave" : "border-transparent hover:bg-superficie-suave",
            )}
          >
            <Muescas nivel={nivel} className={s.color} />
            <span className={cn("font-semibold", s.color)}>{conteos[nivel]}</span>
            {s.texto}
          </button>
        );
      })}
      {resumen ? <span className="ml-auto truncate px-3 text-texto-terciario">{resumen}</span> : null}
    </div>
  );
}
