import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson, ErrorApi } from "@/lib/api";
import { esperarServidor } from "@/lib/servidor-dormido";

vi.mock("@/lib/supabase/client", () => ({
  createSupabaseBrowserClient: () => ({
    auth: {
      getSession: async () => ({ data: { session: { access_token: "t" } }, error: null }),
    },
  }),
}));

// La API simulada: responde a los `ms` milisegundos, o nunca si `ms` es null (dormida sin
// despertar); en los dos casos respeta la cancelación como lo hace fetch.
function apiSimulada(ms: number | null) {
  return vi.fn((_url: URL, init?: RequestInit) =>
    new Promise<Response>((resolve, reject) => {
      init?.signal?.addEventListener("abort", () =>
        reject(new DOMException("The operation was aborted.", "AbortError")),
      );
      if (ms !== null) {
        setTimeout(
          () => resolve(new Response(JSON.stringify({ proyectos: [] }), { status: 200 })),
          ms,
        );
      }
    }),
  );
}

const pedirProyectos = (signal: AbortSignal) => apiJson("/proyectos", { signal });

describe("esperarServidor con la API simulada (SP7-A21)", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.stubEnv("NEXT_PUBLIC_API_URL", "http://api.local");
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
  });

  it("API rápida: responde sin avisar que el servidor despierta", async () => {
    vi.stubGlobal("fetch", apiSimulada(300));
    const alTardar = vi.fn();
    const promesa = esperarServidor(pedirProyectos, { alTardar });

    await vi.advanceTimersByTimeAsync(300);
    await expect(promesa).resolves.toEqual({ proyectos: [] });
    await vi.advanceTimersByTimeAsync(10_000);
    expect(alTardar).not.toHaveBeenCalled();
  });

  it("API lenta (40 s): avisa a los 5 s, no antes, y luego entrega los proyectos", async () => {
    vi.stubGlobal("fetch", apiSimulada(40_000));
    const alTardar = vi.fn();
    const promesa = esperarServidor(pedirProyectos, { alTardar });

    await vi.advanceTimersByTimeAsync(4_999);
    expect(alTardar).not.toHaveBeenCalled();
    await vi.advanceTimersByTimeAsync(1);
    expect(alTardar).toHaveBeenCalledTimes(1);

    await vi.advanceTimersByTimeAsync(35_000);
    await expect(promesa).resolves.toEqual({ proyectos: [] });
    expect(alTardar).toHaveBeenCalledTimes(1);
  });

  it("API que no responde: a los 90 s cancela y da el mensaje para reintentar", async () => {
    const fetchSimulado = apiSimulada(null);
    vi.stubGlobal("fetch", fetchSimulado);
    const alTardar = vi.fn();
    const promesa = esperarServidor(pedirProyectos, { alTardar });
    const resultado = promesa.catch((error: unknown) => error);

    await vi.advanceTimersByTimeAsync(89_999);
    expect(alTardar).toHaveBeenCalledTimes(1);
    await vi.advanceTimersByTimeAsync(1);

    expect(await resultado).toEqual(
      new ErrorApi(
        "El servidor no respondió en 90 segundos. Revisa tu conexión e inténtalo de nuevo.",
        null,
      ),
    );
    const init = fetchSimulado.mock.calls[0][1] as RequestInit;
    expect(init.signal?.aborted).toBe(true);
  });

  it("API apagada (sin conexión): tras el único reintento (2 s) llega el error de red, sin esperar 90 s", async () => {
    // S043-P3: una lectura se reintenta una vez tras 2 s si hubo fallo de red; antes llegaba de inmediato.
    const falso = vi.fn(async () => Promise.reject(new TypeError("Failed to fetch")));
    vi.stubGlobal("fetch", falso);
    const alTardar = vi.fn();
    const resultado = esperarServidor(pedirProyectos, { alTardar }).catch((e: unknown) => e);

    await vi.advanceTimersByTimeAsync(2_000);
    expect(falso).toHaveBeenCalledTimes(2);
    expect(await resultado).toEqual(
      new ErrorApi(
        "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
        null,
      ),
    );
    await vi.advanceTimersByTimeAsync(10_000);
    expect(alTardar).not.toHaveBeenCalled();
  });
});
