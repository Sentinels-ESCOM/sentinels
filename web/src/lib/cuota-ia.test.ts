import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson } from "@/lib/api";
import { consultarCuotaIa } from "./cuota-ia";

vi.mock("@/lib/api", () => ({
  apiJson: vi.fn(),
}));

describe("consultarCuotaIa", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("returns the values from GET /cuota", async () => {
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

  it("shows the explicit error state if GET /cuota fails", async () => {
    vi.mocked(apiJson).mockRejectedValue(new Error("404"));

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });

  it("rejects an invalid response instead of inventing quota values", async () => {
    vi.mocked(apiJson).mockResolvedValue({ usadas: 0, limite: 10 });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });
});
