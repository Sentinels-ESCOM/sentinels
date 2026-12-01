import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson, ErrorApi } from "@/lib/api";
import { AVISO_SIN_CONTEXTO, contextoVacio, proyectoSinContexto } from "@/lib/contexto-proyecto";

vi.mock("@/lib/api", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/api")>()),
  apiJson: vi.fn(),
}));

// S042-P3 (g, T05.3). La API responde {texto: "", actualizado_en: null} cuando no hay contexto.
describe("contextoVacio", () => {
  it("texto vacío o solo espacios es «sin contexto»", () => {
    expect(contextoVacio({ texto: "", actualizado_en: null })).toBe(true);
    expect(contextoVacio({ texto: "  \n " })).toBe(true);
    expect(contextoVacio({ contexto: "" })).toBe(true);
  });

  it("con texto, o con una respuesta que no se entiende, no lo es", () => {
    expect(contextoVacio({ texto: "Todo descuento mayor al 20 % pide autorización." })).toBe(false);
    expect(contextoVacio({})).toBe(false);
    expect(contextoVacio(null)).toBe(false);
    expect(contextoVacio("")).toBe(false);
  });
});

describe("proyectoSinContexto", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("consulta el contexto del proyecto y dice si está vacío", async () => {
    vi.mocked(apiJson).mockResolvedValue({ texto: "", actualizado_en: null });
    await expect(proyectoSinContexto("p-1")).resolves.toBe(true);
    expect(apiJson).toHaveBeenCalledWith("/proyectos/p-1/contexto");
  });

  it("con contexto guardado no avisa", async () => {
    vi.mocked(apiJson).mockResolvedValue({ texto: "Reglas del negocio.", actualizado_en: "2026-11-30T12:00:00Z" });
    await expect(proyectoSinContexto("p-1")).resolves.toBe(false);
  });

  it("si la consulta falla no avisa ni lanza: el tablero no se rompe", async () => {
    vi.mocked(apiJson).mockRejectedValue(new ErrorApi("El servicio externo no respondió.", 503));
    await expect(proyectoSinContexto("p-1")).resolves.toBe(false);
    vi.mocked(apiJson).mockRejectedValue(new TypeError("Failed to fetch"));
    await expect(proyectoSinContexto("p-1")).resolves.toBe(false);
  });

  it("el aviso es el texto acordado", () => {
    expect(AVISO_SIN_CONTEXTO).toBe(
      "Este proyecto no tiene contexto; el análisis se hizo solo con el código.",
    );
  });
});
