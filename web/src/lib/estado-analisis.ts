import { ErrorApi } from "@/lib/api";

/** Qué muestra la pantalla de análisis cuando `GET /proyectos/{id}/analisis/ultimo` falla. */
export type EstadoErrorAnalisis =
  | { tipo: "sin-analisis" }
  | { tipo: "ajeno" }
  | { tipo: "error"; mensaje: string };

function codigoDe(payload: unknown): string | null {
  if (typeof payload === "object" && payload !== null && "codigo" in payload) {
    const codigo = (payload as { codigo: unknown }).codigo;
    if (typeof codigo === "string" && codigo.trim()) return codigo.trim();
  }
  return null;
}

/**
 * La API responde 404 `no_encontrado` tanto si el proyecto es ajeno (RN-05, sin distinguir) como si
 * todavía no tiene análisis («Este proyecto todavía no se ha analizado.»). Por eso se decide por el
 * código y el texto: un 404 cuyo código, si viene, es `no_encontrado` y cuyo mensaje habla de
 * «analizado» es «sin análisis»; cualquier otro 404, «ajeno».
 */
export function estadoDesdeErrorAnalisis(error: unknown): EstadoErrorAnalisis {
  if (error instanceof ErrorApi && error.status === 404) {
    const codigo = codigoDe(error.payload);
    const codigoCompatible = codigo === null || codigo === "no_encontrado";
    if (codigoCompatible && /analizado/.test(error.message)) {
      return { tipo: "sin-analisis" };
    }
    // Cualquier otro 404 es un proyecto que no existe o es de otra cuenta (SP5-A17.2)
    return { tipo: "ajeno" };
  }
  return {
    tipo: "error",
    mensaje: error instanceof Error ? error.message : "No se pudo leer el análisis.",
  };
}

export const MENSAJE_ANALISIS_ILEGIBLE =
  "La API devolvió el análisis con un formato que no se pudo leer. Inténtalo de nuevo.";

/**
 * S042-P3 (m): comprobación mínima de la respuesta 200 de `GET …/analisis/ultimo` antes de
 * pintarla. El tablero recorre `hallazgos`, `reglas_evaluadas` y `por_regla`; si alguno no viene
 * con su forma, la pantalla se rompía entera. No valida cada hallazgo: eso es del contrato.
 */
export function esAnalisisLegible(
  valor: unknown,
): valor is { hallazgos: unknown[]; reglas_evaluadas: unknown[]; por_regla: Record<string, unknown> } {
  if (typeof valor !== "object" || valor === null) return false;
  const v = valor as Record<string, unknown>;
  return (
    Array.isArray(v.hallazgos) &&
    Array.isArray(v.reglas_evaluadas) &&
    typeof v.por_regla === "object" &&
    v.por_regla !== null &&
    !Array.isArray(v.por_regla)
  );
}
