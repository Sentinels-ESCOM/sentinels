"use client";

import { useEffect, useState } from "react";
import {
  esModoPremium,
  guardarModeloPreferido,
  obtenerModeloPreferido,
  type ModeloIa,
} from "@/lib/modelo-preferido";
import { cn } from "@/lib/utils";

/**
 * Selector compacto de modelo de IA (Sprint 7 - SP7-A08).
 * Solo se muestra si el usuario ha activado el acceso Premium / Laboratorio.
 * Permite alternar al instante entre Gemini y Claude sin recargar ni tocar la base de datos.
 */
export function SelectorModeloIa({
  className,
  onCambio,
}: {
  className?: string;
  onCambio?: (modelo: ModeloIa) => void;
}) {
  const [montado, setMontado] = useState(false);
  const [esPremium, setEsPremium] = useState(false);
  const [modelo, setModelo] = useState<ModeloIa>("gemini");

  useEffect(() => {
    setMontado(true);
    setEsPremium(esModoPremium());
    setModelo(obtenerModeloPreferido());
  }, []);

  if (!montado || !esPremium) {
    return null;
  }

  function seleccionar(nuevoModelo: ModeloIa) {
    setModelo(nuevoModelo);
    guardarModeloPreferido(nuevoModelo);
    onCambio?.(nuevoModelo);
  }

  return (
    <div
      role="group"
      aria-label="Selector de motor de IA experimental"
      className={cn(
        "inline-flex items-center gap-1 rounded-md border border-borde-control bg-superficie p-1 text-meta",
        className,
      )}
    >
      <span className="px-1 text-texto-suave">Motor:</span>
      <button
        type="button"
        aria-pressed={modelo === "gemini"}
        onClick={() => seleccionar("gemini")}
        className={cn(
          "rounded px-2 py-0.5 font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-foco",
          modelo === "gemini"
            ? "bg-marca text-texto-sobre-marca shadow-xs"
            : "text-texto hover:bg-superficie-suave",
        )}
      >
        Gemini
      </button>
      <button
        type="button"
        aria-pressed={modelo === "claude"}
        onClick={() => seleccionar("claude")}
        className={cn(
          "flex items-center gap-1 rounded px-2 py-0.5 font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-foco",
          modelo === "claude"
            ? "bg-marca text-texto-sobre-marca shadow-xs"
            : "text-texto hover:bg-superficie-suave",
        )}
      >
        <span>Claude</span>
        <span aria-hidden="true" className="text-acento font-normal">✦</span>
      </button>
    </div>
  );
}
