import { cn } from "@/lib/utils";

// Badge [IA] (design/componentes.md § Badge [IA] y sello de procedencia).
// Firma del sistema: trazo sólido = validada; discontinuo = sin validar. Sin color
// propio para la IA: usa exito/aviso y `[IA]` en corchetes mono.
export type EstadoIa = "validada" | "sin-validar" | "descartada" | "sin-explicacion";

const ESTADOS: Record<EstadoIa, { texto: string; clase: string }> = {
  validada: { texto: "validada", clase: "border border-solid border-exito bg-superficie text-exito" },
  "sin-validar": { texto: "sin validar", clase: "border border-dashed border-aviso bg-superficie text-aviso" },
  descartada: {
    texto: "descartada",
    clase: "border border-dashed border-borde-control bg-superficie-suave text-texto-suave line-through",
  },
  "sin-explicacion": { texto: "—", clase: "text-texto-suave" },
};

export function BadgeIa({
  estado,
  modelo,
  textoEstado,
  className,
}: {
  estado: EstadoIa;
  /** Identificador del modelo, p. ej. gemini-3.5-flash-lite (ADR-0005). */
  modelo?: string;
  textoEstado?: string;
  className?: string;
}) {
  const e = ESTADOS[estado];
  const texto = textoEstado ?? e.texto;
  return (
    <span className={cn("inline-flex items-center gap-2", className)}>
      <span
        data-estado-ia={estado}
        className={cn("inline-flex h-5 shrink-0 items-center gap-1 rounded-sm px-1.5 text-meta font-medium whitespace-nowrap", e.clase)}
      >
        <span className="font-mono">[IA]</span>
        {estado === "sin-explicacion" ? <span>{texto}<span className="sr-only"> sin explicación</span></span> : texto}
      </span>
      {modelo ? <span className="font-mono text-codigo text-texto-terciario">{modelo}</span> : null}
    </span>
  );
}
