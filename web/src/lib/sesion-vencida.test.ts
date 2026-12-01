import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

// S042-P3 (T02.5): sin sesión, o con un 401 `sin_sesion` de la API, la web va a /entrar con un
// aviso. El 401 de /github/* significa «GitHub sin conectar» y NO debe redirigir.
// Los destinos y los casos están escritos a mano.

const sesion = vi.hoisted(() => ({ actual: { access_token: "t" } as { access_token: string } | null }));

vi.mock("@/lib/supabase/client", () => ({
  createSupabaseBrowserClient: () => ({
    auth: { getSession: async () => ({ data: { session: sesion.actual }, error: null }) },
  }),
}));

import {
  apiFetch,
  apiJson,
  ErrorApi,
  esSesionVencida,
  irAEntrarPorSesionVencida,
} from "@/lib/api";

function ponerVentana(pathname: string) {
  const assign = vi.fn();
  vi.stubGlobal("window", { location: { pathname, assign } });
  return assign;
}

function responder(status: number, cuerpo: unknown) {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => new Response(JSON.stringify(cuerpo), { status })),
  );
}

beforeEach(() => {
  sesion.actual = { access_token: "t" };
  vi.stubEnv("NEXT_PUBLIC_API_URL", "http://api.prueba");
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

describe("esSesionVencida", () => {
  it("un 401 con el código sin_sesion es sesión vencida", () => {
    expect(esSesionVencida("/proyectos", 401, { codigo: "sin_sesion", mensaje: "Inicia sesión para continuar." })).toBe(true);
  });

  it("un 401 sin cuerpo (contrato anterior) también", () => {
    expect(esSesionVencida("/cuota", 401, null)).toBe(true);
  });

  it("el 401 de /github/* es «GitHub sin conectar», no sesión vencida", () => {
    const cuerpo = { codigo: "sin_sesion", mensaje: "Conecta tu cuenta de GitHub." };
    expect(esSesionVencida("/github/repos", 401, cuerpo)).toBe(false);
    expect(esSesionVencida("/github/conexion", 401, cuerpo)).toBe(false);
  });

  it("otros estados u otros códigos no lo son", () => {
    expect(esSesionVencida("/proyectos", 403, { codigo: "sin_permiso" })).toBe(false);
    expect(esSesionVencida("/proyectos", 404, { codigo: "no_encontrado" })).toBe(false);
    expect(esSesionVencida("/proyectos", 401, { codigo: "otro_codigo" })).toBe(false);
  });
});

describe("irAEntrarPorSesionVencida", () => {
  it("desde una pantalla con sesión va a /entrar con el motivo", () => {
    const assign = ponerVentana("/proyectos/abc/analisis");
    irAEntrarPorSesionVencida();
    expect(assign).toHaveBeenCalledTimes(1);
    expect(assign).toHaveBeenCalledWith("/entrar?motivo=sesion-vencida");
  });

  it("desde /entrar, la portada o el registro no hace nada (sin ciclos)", () => {
    for (const ruta of ["/entrar", "/", "/registro", "/auth/callback"]) {
      const assign = ponerVentana(ruta);
      irAEntrarPorSesionVencida();
      expect(assign).not.toHaveBeenCalled();
    }
  });
});

describe("apiFetch y apiJson ante la sesión vencida", () => {
  it("un 401 sin_sesion de la API manda a /entrar y la respuesta sigue siendo legible", async () => {
    const assign = ponerVentana("/inicio");
    responder(401, { codigo: "sin_sesion", mensaje: "Inicia sesión para continuar." });

    const respuesta = await apiFetch("/inicio");

    expect(assign).toHaveBeenCalledWith("/entrar?motivo=sesion-vencida");
    expect(await respuesta.json()).toEqual({ codigo: "sin_sesion", mensaje: "Inicia sesión para continuar." });
  });

  it("el 401 de GET /github/repos NO manda a /entrar", async () => {
    const assign = ponerVentana("/proyectos/abc");
    responder(401, { codigo: "sin_sesion", mensaje: "Conecta tu cuenta de GitHub." });

    await expect(apiJson("/github/repos")).rejects.toThrow("Conecta tu cuenta de GitHub.");

    expect(assign).not.toHaveBeenCalled();
  });

  it("un 403 o un 404 no mandan a /entrar", async () => {
    const assign = ponerVentana("/proyectos/abc");
    responder(404, { codigo: "no_encontrado", mensaje: "No encontramos el recurso solicitado." });
    await expect(apiJson("/proyectos/abc")).rejects.toThrow("No encontramos el recurso solicitado.");
    expect(assign).not.toHaveBeenCalled();
  });

  it("sin sesión en el navegador manda a /entrar y falla como 401 sin_sesion, sin llamar a la API", async () => {
    sesion.actual = null;
    const assign = ponerVentana("/proyectos");
    const fetchEspia = vi.fn();
    vi.stubGlobal("fetch", fetchEspia);

    const error = await apiJson("/proyectos").catch((e: unknown) => e);

    expect(error).toBeInstanceOf(ErrorApi);
    expect((error as ErrorApi).status).toBe(401);
    expect((error as ErrorApi).message).toBe("Tu sesión venció; inicia sesión de nuevo.");
    expect((error as ErrorApi).payload).toEqual({
      codigo: "sin_sesion",
      mensaje: "Tu sesión venció; inicia sesión de nuevo.",
    });
    expect(assign).toHaveBeenCalledWith("/entrar?motivo=sesion-vencida");
    expect(fetchEspia).not.toHaveBeenCalled();
  });
});
