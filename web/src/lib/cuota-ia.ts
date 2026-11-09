import { apiJson } from "@/lib/api";

export type CuotaIa = {
  usadas: number;
  limite: number;
  restantes: number;
};

export type EstadoCuota =
  | { tipo: "lista"; cuota: CuotaIa }
  | { tipo: "error"; mensaje: "No se pudo leer la cuota de IA" };

/** Consultas de IA por día y por cuenta (RN-10); el valor real llega de GET /cuota. */
export const LIMITE_CONSULTAS_DIA = 20;

export function textoCuotaIa(cuota: CuotaIa): string {
  return `Consultas de IA hoy: ${cuota.restantes} de ${cuota.limite}`;
}

/** Junto a la cuota del encabezado (SP7-A22.1): dice cuánto gasta cada consulta. */
export function textoGastoConsulta(): string {
  return "cada consulta usa 1";
}

/** Bajo cada botón de IA (SP7-A22.1). Con las restantes conocidas, también cuántas quedan. */
export function textoConsumoIa(
  restantes?: number | null,
  limite: number = LIMITE_CONSULTAS_DIA,
): string {
  const base = `Usa 1 de las ${limite} consultas de IA del día`;
  return typeof restantes === "number" ? `${base} · te quedan ${restantes}.` : `${base}.`;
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
    if (esCuotaIa(respuesta)) return { tipo: "lista", cuota: respuesta };
  } catch {
    return { tipo: "error", mensaje: "No se pudo leer la cuota de IA" };
  }

  return { tipo: "error", mensaje: "No se pudo leer la cuota de IA" };
}
