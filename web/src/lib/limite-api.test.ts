import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiFetch, apiJson, ErrorApi, MENSAJE_TARDO_DEMASIADO } from "@/lib/api";
import {
  ESPERA_REINTENTO_MS,
  fetchConLimite,
  LIMITE_ESCRITURA_MS,
  LIMITE_LECTURA_MS,
  TiempoAgotadoError,
} from "@/lib/limite-api";
import { reiniciarEstadoDespertando } from "@/lib/estado-despertando";

// S043-P3: límite en TODAS las llamadas y un reintento solo en lecturas. `fetch` es un guion; los
// esperados (cuántas llamadas, cuánto se espera, qué error) están escritos a mano.

vi.mock("@/lib/supabase/client", () => ({
  createSupabaseBrowserClient: () => ({
    auth: { getSession: async () => ({ data: { session: { access_token: "t" } }, error: null }) },
  }),
}));

type Paso = number | Error | "colgar";

/** `fetch` falso: cada llamada consume un paso (estado HTTP, error de red o «nunca contesta»). */
function guion(...pasos: Paso[]) {
  const llamadas: { url: string; metodo: string }[] = [];
  const falso = vi.fn((url: URL | string, init?: RequestInit) => {
    const paso = pasos[Math.min(llamadas.length, pasos.length - 1)];
    llamadas.push({ url: String(url), metodo: init?.method ?? "GET" });
    return new Promise<Response>((resolver, rechazar) => {
      if (paso === "colgar") {
        init?.signal?.addEventListener("abort", () =>
          rechazar(new DOMException("The operation was aborted.", "AbortError")),
        );
        return;
      }
      if (paso instanceof Error) return rechazar(paso);
      resolver(new Response(JSON.stringify({ ok: true }), { status: paso }));
    });
  });
  vi.stubGlobal("fetch", falso);
  return { falso, llamadas };
}

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubEnv("NEXT_PUBLIC_API_URL", "http://api.local");
  reiniciarEstadoDespertando();
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

describe("límite de tiempo por grupo", () => {
  it("las cifras de los grupos son 20 s para lecturas y 95 s para lo demás", () => {
    expect(LIMITE_LECTURA_MS).toBe(20_000);
    expect(LIMITE_ESCRITURA_MS).toBe(95_000);
    expect(ESPERA_REINTENTO_MS).toBe(2_000);
  });

  it("una lectura que no contesta se corta a los 20 s con el mensaje estable (apiFetch, sin señal)", async () => {
    const { llamadas } = guion("colgar");
    const pedir = apiJson("/cuota").catch((e: unknown) => e);

    await vi.advanceTimersByTimeAsync(20_000); // primer intento agotado
    await vi.advanceTimersByTimeAsync(ESPERA_REINTENTO_MS); // la espera del reintento
    await vi.advanceTimersByTimeAsync(20_000); // segundo intento agotado
    const error = await pedir;

    expect(error).toBeInstanceOf(ErrorApi);
    expect((error as ErrorApi).message).toBe(MENSAJE_TARDO_DEMASIADO);
    expect((error as ErrorApi).status).toBeNull();
    expect(llamadas).toHaveLength(2);
  });

  it("un POST no se corta a los 20 s: espera hasta 95 s y entonces da el mismo mensaje, con UNA llamada", async () => {
    const { llamadas } = guion("colgar");
    const pedir = apiJson("/proyectos/p1/analisis/a1/resumen", { method: "POST" }).catch((e: unknown) => e);

    await vi.advanceTimersByTimeAsync(94_999);
    expect(llamadas).toHaveLength(1);
    let terminado = false;
    void pedir.then(() => (terminado = true));
    await vi.advanceTimersByTimeAsync(0);
    expect(terminado).toBe(false);

    await vi.advanceTimersByTimeAsync(1);
    const error = await pedir;
    expect((error as ErrorApi).message).toBe(MENSAJE_TARDO_DEMASIADO);
    expect(llamadas).toHaveLength(1);
  });

  it("quien manda con su propia señal (esperarServidor, 90 s) no se acorta a 20 s", async () => {
    const control = new AbortController();
    guion("colgar");
    const pedir = apiFetch("/proyectos", { signal: control.signal }).catch((e: unknown) => e);

    await vi.advanceTimersByTimeAsync(60_000);
    let terminado = false;
    void pedir.then(() => (terminado = true));
    await vi.advanceTimersByTimeAsync(0);
    expect(terminado).toBe(false); // a los 60 s sigue esperando

    control.abort();
    const error = await pedir;
    expect((error as Error).name).toBe("AbortError");
  });
});

describe("un reintento solo en GET", () => {
  it("fallo de red y luego 200: dos llamadas y 2 s de espera", async () => {
    const { llamadas } = guion(new TypeError("Failed to fetch"), 200);
    const pedir = fetchConLimite("http://api.local/cuota");

    await vi.advanceTimersByTimeAsync(ESPERA_REINTENTO_MS - 1);
    expect(llamadas).toHaveLength(1); // todavía esperando
    await vi.advanceTimersByTimeAsync(1);
    const respuesta = await pedir;

    expect(respuesta.status).toBe(200);
    expect(llamadas).toHaveLength(2);
  });

  it.each([502, 503, 504])("un %i y luego 200: se reintenta una vez", async (estado) => {
    const { llamadas } = guion(estado, 200);
    const pedir = fetchConLimite("http://api.local/inicio");

    await vi.advanceTimersByTimeAsync(ESPERA_REINTENTO_MS);
    const respuesta = await pedir;

    expect(respuesta.status).toBe(200);
    expect(llamadas).toHaveLength(2);
  });

  it("dos 503 seguidos: devuelve el 503 sin un tercer intento", async () => {
    const { llamadas } = guion(503, 503, 200);
    const pedir = fetchConLimite("http://api.local/inicio");

    await vi.advanceTimersByTimeAsync(ESPERA_REINTENTO_MS);
    const respuesta = await pedir;

    expect(respuesta.status).toBe(503);
    expect(llamadas).toHaveLength(2);
  });

  it.each([400, 401, 404, 500])("un %i en GET no se reintenta", async (estado) => {
    const { llamadas } = guion(estado, 200);

    const respuesta = await fetchConLimite("http://api.local/cuota");

    expect(respuesta.status).toBe(estado);
    expect(llamadas).toHaveLength(1);
  });

  it.each(["POST", "PUT", "DELETE"])("NEGATIVA: un %s con 503 no se reintenta (cuota y análisis no se duplican)", async (metodo) => {
    const { llamadas } = guion(503, 200);

    const respuesta = await fetchConLimite("http://api.local/proyectos/p1/analisis", { method: metodo });

    expect(respuesta.status).toBe(503);
    expect(llamadas).toHaveLength(1);
  });

  it("NEGATIVA: un POST con fallo de red tampoco se reintenta", async () => {
    const { llamadas } = guion(new TypeError("Failed to fetch"), 200);

    await expect(
      fetchConLimite("http://api.local/proyectos/p1/analisis", { method: "POST" }),
    ).rejects.toBeInstanceOf(TypeError);

    expect(llamadas).toHaveLength(1);
  });

  it("si quien llama cancela, no se reintenta", async () => {
    const control = new AbortController();
    const { llamadas } = guion("colgar", 200);
    const pedir = fetchConLimite("http://api.local/cuota", { signal: control.signal }, { limiteMs: null }).catch(
      (e: unknown) => e,
    );

    control.abort();
    const error = await pedir;

    expect((error as Error).name).toBe("AbortError");
    expect(llamadas).toHaveLength(1);
  });

  it("un tiempo agotado en lectura también se reintenta una vez", async () => {
    const { llamadas } = guion("colgar", 200);
    const pedir = fetchConLimite("http://api.local/cuota", {}, { limiteMs: 1_000 });

    await vi.advanceTimersByTimeAsync(1_000 + ESPERA_REINTENTO_MS);
    const respuesta = await pedir;

    expect(respuesta.status).toBe(200);
    expect(llamadas).toHaveLength(2);
  });

  it("dos tiempos agotados seguidos lanzan TiempoAgotadoError", async () => {
    guion("colgar");
    const pedir = fetchConLimite("http://api.local/cuota", {}, { limiteMs: 1_000 }).catch((e: unknown) => e);

    await vi.advanceTimersByTimeAsync(1_000 + ESPERA_REINTENTO_MS + 1_000);

    expect(await pedir).toBeInstanceOf(TiempoAgotadoError);
  });
});
