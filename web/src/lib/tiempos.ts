// SP8-A15 · RF-20: tiempos antes y después de una alternativa de optimización (diseño
// design/pantallas/sp08 §4). Forma del contrato v0.8 (SP8-A13, Jessica): `tiempos` en cada
// alternativa, `null` cuando el hallazgo no es de optimización.
//   medido:    original_ms, optimizada_ms (mediana, ms), mejora_pct (con signo: + más rápida,
//              − más lenta), corridas (>= 1), motivo (string | null).
//   no medido: motivo obligatorio y ninguna cifra.
// Regla del diseño: «No medido» no lleva cifras, ni «0 ms», ni «—»; sin corridas no hay mejora.
// Lo que llegue fuera del contrato se descarta (nunca se muestra un número dudoso).

export type TiemposMedidos = {
  estado: "medido";
  original_ms: number;
  optimizada_ms: number;
  mejora_pct: number;
  corridas: number;
  motivo: string | null;
};

export type TiemposNoMedidos = { estado: "no medido"; motivo: string };

export type TiemposAlternativa = TiemposMedidos | TiemposNoMedidos;

function esObjeto(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null && !Array.isArray(valor);
}

function numeroNoNegativo(valor: unknown): valor is number {
  return typeof valor === "number" && Number.isFinite(valor) && valor >= 0;
}

/** `tiempos` de una alternativa; `null` si no viene o no cumple el contrato v0.8. */
export function parsearTiempos(valor: unknown): TiemposAlternativa | null {
  if (!esObjeto(valor)) return null;

  if (valor.estado === "no medido") {
    const sinCifras = ["original_ms", "optimizada_ms", "mejora_pct", "corridas"].every(
      (campo) => valor[campo] === null || valor[campo] === undefined,
    );
    if (!sinCifras || typeof valor.motivo !== "string" || !valor.motivo.trim()) return null;
    return { estado: "no medido", motivo: valor.motivo.trim() };
  }

  if (valor.estado === "medido") {
    const { original_ms, optimizada_ms, mejora_pct, corridas, motivo } = valor;
    if (
      !numeroNoNegativo(original_ms) ||
      !numeroNoNegativo(optimizada_ms) ||
      typeof mejora_pct !== "number" ||
      !Number.isFinite(mejora_pct) ||
      typeof corridas !== "number" ||
      !Number.isInteger(corridas) ||
      corridas < 1 ||
      !(motivo === null || motivo === undefined || typeof motivo === "string")
    ) {
      return null;
    }
    return { estado: "medido", original_ms, optimizada_ms, mejora_pct, corridas, motivo: motivo ?? null };
  }

  return null;
}

const FORMATO_MS = new Intl.NumberFormat("es-MX", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const FORMATO_PCT = new Intl.NumberFormat("es-MX", { maximumFractionDigits: 1 });

/** «12.4 ms» (mediana con un decimal). */
export function textoMs(ms: number): string {
  return `${FORMATO_MS.format(ms)} ms`;
}

/** «75 %»; por debajo de 1 % con un decimal para no mostrar «0 %» de algo que sí cambió. */
export function textoPorcentaje(pct: number): string {
  const absoluto = Math.abs(pct);
  const redondeado = absoluto < 1 ? Math.round(absoluto * 10) / 10 : Math.round(absoluto);
  return `${FORMATO_PCT.format(redondeado)} %`;
}

export type ResumenTiempos =
  | { tipo: "mejora"; titulo: string; detalle: string; columna: string }
  | { tipo: "mas-lenta"; titulo: string; columna: string }
  | { tipo: "no-medido"; titulo: string; motivo: string; columna: string };

/** Textos del diseño para la tarjeta y la columna «Tiempo» de la comparación. */
export function resumenTiempos(tiempos: TiemposAlternativa): ResumenTiempos {
  if (tiempos.estado === "no medido") {
    return { tipo: "no-medido", titulo: "No medido", motivo: tiempos.motivo, columna: "No medido" };
  }
  const pct = textoPorcentaje(tiempos.mejora_pct);
  if (tiempos.mejora_pct > 0) {
    return {
      tipo: "mejora",
      titulo: `${pct} menos tiempo`,
      detalle: `${textoMs(tiempos.optimizada_ms)} contra ${textoMs(tiempos.original_ms)}`,
      columna: `${pct} menos`,
    };
  }
  // PROVISIONAL (mejora_pct = 0): el diseño no trae este caso; se trata como «no es más rápida».
  if (tiempos.mejora_pct === 0) {
    return { tipo: "mas-lenta", titulo: "No es más rápida: tarda lo mismo", columna: "Igual" };
  }
  return { tipo: "mas-lenta", titulo: `No es más rápida: ${pct} más lenta`, columna: `${pct} más lenta` };
}

/** Ancho de cada barra en %, relativo a la más larga (la más larga ocupa el 100 %). */
export function anchosBarras(tiempos: TiemposMedidos): { original: number; optimizada: number } {
  const mayor = Math.max(tiempos.original_ms, tiempos.optimizada_ms);
  if (mayor <= 0) return { original: 0, optimizada: 0 };
  return {
    original: Math.round((tiempos.original_ms / mayor) * 100),
    optimizada: Math.round((tiempos.optimizada_ms / mayor) * 100),
  };
}

/** Pie de la tarjeta medida: «Mediana de 15 corridas con la misma entrada. Medido en el entorno aislado.» */
export function textoCorridas(corridas: number): string {
  return corridas === 1 ? "1 corrida" : `${corridas} corridas`;
}
