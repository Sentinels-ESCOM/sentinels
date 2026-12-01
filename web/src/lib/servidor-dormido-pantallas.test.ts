import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson } from "@/lib/api";
import { leerConfiguracion } from "@/lib/administracion";
import { leerReglas } from "@/lib/reglas-negocio";

// S042-P3 (l): con la API dormida, administración y reglas se quedaban en un esqueleto mudo.
// Ahora avisan a los 5 s y dejan de esperar a los 90 s. Los tiempos y textos están escritos a mano.

vi.mock("@/lib/api", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/api")>()),
  apiJson: vi.fn(),
}));

const nuncaResponde = () => new Promise<unknown>(() => undefined);

beforeEach(() => {
  vi.useFakeTimers();
  vi.mocked(apiJson).mockReset();
});

afterEach(() => {
  vi.useRealTimers();
});

describe.each([
  ["administración", (alTardar: () => void) => leerConfiguracion({ alTardar }), "/admin/configuracion"],
  ["reglas de negocio", (alTardar: () => void) => leerReglas("p-1", { alTardar }), "/proyectos/p-1/contexto/elementos"],
] as const)("carga de %s con la API dormida", (_nombre, leer, ruta) => {
  it("avisa a los 5 s, no antes, y una sola vez", async () => {
    vi.mocked(apiJson).mockImplementation(nuncaResponde);
    const alTardar = vi.fn();
    void leer(alTardar);

    await vi.advanceTimersByTimeAsync(4_999);
    expect(alTardar).not.toHaveBeenCalled();
    await vi.advanceTimersByTimeAsync(1);
    expect(alTardar).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(60_000);
    expect(alTardar).toHaveBeenCalledTimes(1);
    expect(apiJson).toHaveBeenCalledWith(ruta, { signal: expect.any(AbortSignal) });
  });

  it("a los 90 s deja de esperar y devuelve el error con su mensaje", async () => {
    vi.mocked(apiJson).mockImplementation(nuncaResponde);
    const promesa = leer(() => undefined);

    await vi.advanceTimersByTimeAsync(90_000);

    await expect(promesa).resolves.toEqual({
      tipo: "error",
      mensaje: "El servidor no respondió en 90 segundos. Revisa tu conexión e inténtalo de nuevo.",
    });
  });

  it("si responde a tiempo no avisa", async () => {
    vi.mocked(apiJson).mockResolvedValue({ elementos: [], actualizado_en: null });
    const alTardar = vi.fn();
    await leer(alTardar);
    await vi.advanceTimersByTimeAsync(10_000);
    expect(alTardar).not.toHaveBeenCalled();
  });
});
