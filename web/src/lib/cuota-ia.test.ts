import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson, ErrorApi } from "@/lib/api";
import { consultarCuotaIa, textoCuotaIa } from "./cuota-ia";

vi.mock("@/lib/api", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/api")>()),
  apiJson: vi.fn(),
}));

describe("consultarCuotaIa", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("devuelve los tres enteros del contrato de GET /cuota", async () => {
    vi.mocked(apiJson).mockResolvedValue({
      usadas: 2,
      limite: 10,
      restantes: 8,
    });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "lista",
      cuota: { usadas: 2, limite: 10, restantes: 8 },
    });
    expect(apiJson).toHaveBeenCalledWith("/cuota");
  });

  it("acepta la cuota agotada sin convertir cero en un error", async () => {
    vi.mocked(apiJson).mockResolvedValue({
      usadas: 20,
      limite: 20,
      restantes: 0,
    });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "lista",
      cuota: { usadas: 20, limite: 20, restantes: 0 },
    });
  });

  it("formatea el texto visible exactamente como lo pide A37.3", () => {
    expect(textoCuotaIa({ usadas: 2, limite: 10, restantes: 8 })).toBe(
      "Consultas de IA hoy: 8 de 10",
    );
    expect(textoCuotaIa({ usadas: 20, limite: 20, restantes: 0 })).toBe(
      "Consultas de IA hoy: 0 de 20",
    );
  });

  it("muestra el mensaje explícito si el endpoint responde 401", async () => {
    vi.mocked(apiJson).mockRejectedValue(new ErrorApi("Inicia sesión para continuar.", 401));

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });

  it("muestra el mismo mensaje si la API no responde y no inventa cifras", async () => {
    vi.mocked(apiJson).mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });

  it("rechaza respuestas incompletas o inconsistentes sin inventar valores", async () => {
    vi.mocked(apiJson).mockResolvedValue({ usadas: 0, limite: 10 });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });

    vi.mocked(apiJson).mockResolvedValue({
      usadas: 2,
      limite: 10,
      restantes: 2,
    });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });
});
