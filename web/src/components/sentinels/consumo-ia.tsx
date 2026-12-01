"use client";

import { textoConsumoIa } from "@/lib/cuota-ia";
import { useCuotaIa } from "@/lib/usar-cuota-ia";
import { cn } from "@/lib/utils";

/**
 * La línea «Usa 1 de las N consultas de IA del día» bajo cada botón de IA (SP7-A22.1).
 * S042-P3 (T09.7): N es el límite real de GET /cuota; mientras no se conoce, el texto va sin número.
 */
export function ConsumoIa({ className }: { className?: string }) {
  const cuota = useCuotaIa();
  return (
    <p className={cn("text-meta text-texto-secundario", className)}>
      {textoConsumoIa(cuota?.restantes, cuota?.limite)}
    </p>
  );
}
