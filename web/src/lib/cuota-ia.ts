import { apiJson } from "@/lib/api";

export type CuotaIa = {
  usadas: number;
  limite: number;
  restantes: number;
};

export type EstadoCuota =
  | { tipo: "lista"; cuota: CuotaIa }
  | { tipo: "error"; mensaje: "No se pudo leer la cuota de IA" };

export function textoCuotaIa(cuota: CuotaIa): string {
  return `Consultas de IA hoy: ${cuota.restantes} de ${cuota.limite}`;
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
