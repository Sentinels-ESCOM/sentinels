import { describe, expect, it } from "vitest";
import { ErrorApi, leerRespuesta } from "@/lib/api";
import {
  esAnalisisLegible,
  estadoDesdeErrorAnalisis,
  MENSAJE_ANALISIS_ILEGIBLE,
} from "@/lib/estado-analisis";

// S036-P6: lo que respondió producción (19-nov 22:30) para un proyecto nuevo con su zip.
const SIN_ANALISIS_V08 = {
  codigo: "no_encontrado",
  mensaje: "Este proyecto todavía no se ha analizado.",
};

async function errorDe(cuerpo: unknown, status: number): Promise<unknown> {
  try {
    await leerRespuesta(new Response(JSON.stringify(cuerpo), { status }));
  } catch (error) {
    return error;
  }
  throw new Error("leerRespuesta no lanzó");
}

describe("estadoDesdeErrorAnalisis", () => {
  it("un 404 v0.8 «todavía no se ha analizado» es «sin análisis», no «ajeno»", async () => {
    const error = await errorDe(SIN_ANALISIS_V08, 404);
    expect(estadoDesdeErrorAnalisis(error)).toEqual({ tipo: "sin-analisis" });
  });

  it("un 404 v0.8 de proyecto ajeno o inexistente es «ajeno»", async () => {
    const error = await errorDe(
      { codigo: "no_encontrado", mensaje: "No se encontró el recurso." },
      404,
    );
    expect(estadoDesdeErrorAnalisis(error)).toEqual({ tipo: "ajeno" });
  });

  it("un 404 con el formato viejo (detail) sigue dando «sin análisis»", async () => {
    const error = await errorDe({ detail: "Este proyecto todavía no se ha analizado." }, 404);
    expect(estadoDesdeErrorAnalisis(error)).toEqual({ tipo: "sin-analisis" });
  });

  it("si el código no es no_encontrado, el texto solo no basta: «ajeno»", () => {
    const error = new ErrorApi("algo analizado", 404, { codigo: "otro", mensaje: "algo analizado" });
    expect(estadoDesdeErrorAnalisis(error)).toEqual({ tipo: "ajeno" });
  });

  it("un 500 muestra el mensaje de la API", async () => {
    const error = await errorDe({ codigo: "error_interno", mensaje: "Falló el análisis." }, 500);
    expect(estadoDesdeErrorAnalisis(error)).toEqual({ tipo: "error", mensaje: "Falló el análisis." });
  });
});

// S042-P3 (m): un 200 con otra forma no debe romper el tablero.
describe("esAnalisisLegible", () => {
  const BUENO = {
    analisis_id: "a-1",
    total: 0,
    por_severidad: {},
    por_regla: {},
    reglas_evaluadas: ["ruff E501"],
    version_motor: "0.1.0",
    creado_en: "2026-11-30T12:00:00Z",
    hallazgos: [],
  };

  it("acepta un análisis con sus dos listas y sus conteos por regla, aunque no tenga hallazgos", () => {
    expect(esAnalisisLegible(BUENO)).toBe(true);
  });

  it("rechaza lo que rompería la pantalla", () => {
    expect(esAnalisisLegible(null)).toBe(false);
    expect(esAnalisisLegible("ok")).toBe(false);
    expect(esAnalisisLegible([])).toBe(false);
    expect(esAnalisisLegible({})).toBe(false);
    expect(esAnalisisLegible({ ...BUENO, hallazgos: undefined })).toBe(false);
    expect(esAnalisisLegible({ ...BUENO, hallazgos: { 0: "x" } })).toBe(false);
    expect(esAnalisisLegible({ ...BUENO, reglas_evaluadas: "ruff E501" })).toBe(false);
    expect(esAnalisisLegible({ ...BUENO, por_regla: null })).toBe(false);
    expect(esAnalisisLegible({ ...BUENO, por_regla: [] })).toBe(false);
  });

  it("el mensaje para la pantalla es fijo y pide reintentar", () => {
    expect(MENSAJE_ANALISIS_ILEGIBLE).toBe(
      "La API devolvió el análisis con un formato que no se pudo leer. Inténtalo de nuevo.",
    );
  });
});
