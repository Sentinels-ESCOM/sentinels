import { cn } from "@/lib/utils";

// Severidad (RN-02): rectángulo con borde y muescas 4·3·2·1 (design/sistema.md §7,
// componentes.md § Badge de severidad). La forma la separa de los estados, que
// llevan ícono y no caja. Fondo propio (superficie): nunca va sobre `fondo`.
export type Severidad = "critica" | "alta" | "media" | "baja";

export const SEVERIDADES: Record<Severidad, { texto: string; muescas: number; color: string; borde: string; relleno: string }> = {
  critica: { texto: "Crítica", muescas: 4, color: "text-critica", borde: "border-critica", relleno: "bg-critica" },
  alta: { texto: "Alta", muescas: 3, color: "text-alta", borde: "border-alta", relleno: "bg-alta" },
  media: { texto: "Media", muescas: 2, color: "text-media", borde: "border-media", relleno: "bg-media" },
  baja: { texto: "Baja", muescas: 1, color: "text-baja", borde: "border-baja", relleno: "bg-baja" },
};

// Cuatro muescas de 3×10 px; las llenas toman el color del texto (bg-current).
export function Muescas({ nivel, className }: { nivel: Severidad; className?: string }) {
  const llenas = SEVERIDADES[nivel].muescas;
  return (
    <span aria-hidden="true" className={cn("flex gap-px", className)}>
      {[0, 1, 2, 3].map((i) => (
        <span key={i} className={cn("h-2.5 w-[3px]", i < llenas ? "bg-current" : "bg-muesca-vacia")} />
      ))}
    </span>
  );
}

export function BadgeSeveridad({ nivel, className }: { nivel: Severidad; className?: string }) {
  const s = SEVERIDADES[nivel];
  return (
    <span
      data-severidad={nivel}
      className={cn(
        "inline-flex h-5 shrink-0 items-center gap-1.5 rounded-sm border bg-superficie px-1.5 text-meta font-medium whitespace-nowrap",
        s.borde,
        s.color,
        className,
      )}
    >
      <Muescas nivel={nivel} />
      {s.texto}
    </span>
  );
}
