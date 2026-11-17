import { describe, expect, it } from "vitest";
import { ErrorApi } from "@/lib/api";
import { resolverEstadoError } from "@/lib/estado-api";

describe("resolverEstadoError", () => {
  it("prioriza el codigo explícito de la respuesta sobre el HTTP", () => {
    const error = new ErrorApi("mensaje legado", 503, {
      codigo: "ia_no_responde",
      mensaje: "El proveedor no respondió.",
    });

    expect(resolverEstadoError(error)).toEqual({
      codigo: "ia_no_responde",
      mensajeRespaldo: "El proveedor no respondió.",
    });
  });

  it("infiere sin_cuota para HTTP 429 sin codigo", () => {
    expect(resolverEstadoError(new ErrorApi("detail antiguo", 429))).toEqual({
      codigo: "sin_cuota",
      mensajeRespaldo: "detail antiguo",
    });
  });

  it("usa provisionalmente error_interno para HTTP 503 y conserva detail", () => {
    // Provisional hasta que el contrato v0.8 esté integrado en develop.
    expect(resolverEstadoError(new ErrorApi("El motor no está disponible.", 503))).toEqual({
      codigo: "error_interno",
      mensajeRespaldo: "El motor no está disponible.",
    });
  });

  it("resuelve una red apagada como sin_respuesta", () => {
    expect(resolverEstadoError(new ErrorApi("No se pudo conectar.", null))).toEqual({
      codigo: "sin_respuesta",
      mensajeRespaldo: "No se pudo conectar.",
    });
  });

  it("conserva el mensaje para códigos desconocidos", () => {
    const error = new ErrorApi("El error informado por el servidor.", 500, {
      codigo: "nuevo_codigo",
      mensaje: "Texto de respaldo.",
    });

    expect(resolverEstadoError(error)).toEqual({
      codigo: "nuevo_codigo",
      mensajeRespaldo: "Texto de respaldo.",
    });
  });
});
