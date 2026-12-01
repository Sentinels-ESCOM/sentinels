import { apiJson } from "@/lib/api";

export type CuotaIa = {
  usadas: number;
  limite: number;
  restantes: number;
};

export type EstadoCuota =
  | { tipo: "lista"; cuota: CuotaIa }
  | { tipo: "error"; mensaje: "No se pudo leer la cuota de IA" };

// S042-P3 (T09.7): el límite de consultas por día lo fija la administración y llega de GET /cuota.
// Aquí no hay ningún número de respaldo: mientras no se conoce, los textos se escriben sin número.
let ultimaCuota: CuotaIa | null = null;
const suscriptores = new Set<() => void>();

/** La última cuota que respondió GET /cuota en esta pestaña; null si todavía no se conoce. */
export function ultimaCuotaConocida(): CuotaIa | null {
  return ultimaCuota;
}

/** Guarda la cuota leída (o la olvida con null) y avisa a quien la esté mostrando. */
export function recordarCuotaIa(cuota: CuotaIa | null): void {
  ultimaCuota = cuota;
  suscriptores.forEach((avisar) => avisar());
}

export function suscribirCuotaIa(avisar: () => void): () => void {
  suscriptores.add(avisar);
  return () => {
    suscriptores.delete(avisar);
  };
}

export function textoCuotaIa(cuota: CuotaIa): string {
  return `Consultas de IA hoy: ${cuota.restantes} de ${cuota.limite}`;
}

/** Junto a la cuota del encabezado (SP7-A22.1): dice cuánto gasta cada consulta. */
export function textoGastoConsulta(): string {
  return "cada consulta usa 1";
}

/**
 * Bajo cada botón de IA (SP7-A22.1). Con el límite real dice cuántas son; con las restantes,
 * cuántas quedan. Sin el límite no inventa un número.
 */
export function textoConsumoIa(restantes?: number | null, limite?: number | null): string {
  const base =
    typeof limite === "number"
      ? `Usa 1 de las ${limite} consultas de IA del día`
      : "Usa 1 de tus consultas de IA del día";
  return typeof restantes === "number" ? `${base} · te quedan ${restantes}.` : `${base}.`;
}

/** El aviso de cuota agotada (429). Con el límite real lo nombra; sin él, no dice ningún número. */
export function textoSinCuota(limite?: number | null): string {
  const cierre = "Lo que detectó el motor sigue disponible.";
  return typeof limite === "number"
    ? `Usaste las ${limite} consultas de IA de hoy. Mañana vuelves a tener ${limite}. ${cierre}`
    : `Usaste todas tus consultas de IA de hoy. Mañana vuelves a tenerlas. ${cierre}`;
}

/** Aviso a la cuota del encabezado de que una consulta de IA terminó y debe volver a leerse. */
export const EVENTO_CUOTA_IA = "sentinels:cuota-ia";

export function avisarConsultaIa(): void {
  if (typeof window !== "undefined") window.dispatchEvent(new Event(EVENTO_CUOTA_IA));
}

function esCuotaIa(valor: unknown): valor is CuotaIa {
  if (typeof valor !== "object" || valor === null) return false;
  if (!("usadas" in valor) || !("limite" in valor) || !("restantes" in valor)) return false;

  const { usadas, limite, restantes } = valor;
  return (
    Number.isInteger(usadas) &&
    Number.isInteger(limite) &&
    Number.isInteger(restantes) &&
    typeof usadas === "number" &&
    typeof limite === "number" &&
    typeof restantes === "number" &&
    usadas >= 0 &&
    limite >= 0 &&
    restantes >= 0 &&
    usadas <= limite &&
    restantes <= limite &&
    usadas + restantes === limite
  );
}

export async function consultarCuotaIa(): Promise<EstadoCuota> {
  try {
    const respuesta = await apiJson("/cuota");
    if (esCuotaIa(respuesta)) {
      recordarCuotaIa(respuesta);
      return { tipo: "lista", cuota: respuesta };
    }
  } catch {
    return { tipo: "error", mensaje: "No se pudo leer la cuota de IA" };
  }

  return { tipo: "error", mensaje: "No se pudo leer la cuota de IA" };
}
