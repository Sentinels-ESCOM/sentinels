"use client";

import { useSyncExternalStore } from "react";
import { suscribirCuotaIa, ultimaCuotaConocida, type CuotaIa } from "@/lib/cuota-ia";

const sinCuota = () => null;

/** La cuota que ya leyó el encabezado (GET /cuota); null mientras no se conoce. Se actualiza sola. */
export function useCuotaIa(): CuotaIa | null {
  return useSyncExternalStore(suscribirCuotaIa, ultimaCuotaConocida, sinCuota);
}
