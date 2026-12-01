import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  etiquetaVeredicto,
  parsearCorreccion,
  resultadoErrorCorreccion,
  solicitarCorreccion,
} from "@/lib/correccion";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

vi.mock("@/lib/supabase/client", () => ({
  createSupabaseBrowserClient: () => ({
    auth: {
      getSession: async () => ({
        data: { session: { access_token: "test-access-token" } },
        error: null,
      }),
    },
  }),
}));

const fetchMock = vi.fn<typeof fetch>();
vi.stubGlobal("fetch", fetchMock);

const hallazgo: Hallazgo = {
  id: "hallazgo-1",
  archivo: "src/main.py",
  linea: 12,
  regla: "ruff N802",
  rf: "RF-07",
  severidad: "media",
  mensaje: "El nombre de la función no sigue la convención.",
  instrumento: { nombre: "ruff", version: "0.14.0" },
  estado: "detectado por regla",
  version_motor: "1.0.0",
};

const respuestaReal = {
  diff: "--- a/src/main.py\n+++ b/src/main.py\n@@ -1 +1 @@\n-print('x')\n+print('y')",
  modelo: "determinista-v1",
  version: "1.0.0",
  tokens: {
    promptTokenCount: 34,
    candidatesTokenCount: 12,
    totalTokenCount: 46,
  },
  estado: "sin validar",
  veredicto: {
    cumple: true,
    resumen: "cumple los 3 criterios",
    criterios: [
      { nombre: "sintaxis", cumple: true, detalle: "El archivo corregido se puede leer." },
      { nombre: "regla_resuelta", cumple: true, detalle: "La regla dejó de aparecer." },
      {
        nombre: "sin_hallazgos_nuevos",
        cumple: true,
        detalle: "No aparecieron hallazgos nuevos.",
      },
    ],
  },
};

describe("parsearCorreccion", () => {
  it("acepta la estructura real de A06/A15", () => {
    expect(parsearCorreccion(respuestaReal)).toEqual(respuestaReal);
  });

  it("acepta diff null con estado sin corrección", () => {
    expect(
      parsearCorreccion({
        ...respuestaReal,
        diff: null,
        estado: "sin corrección",
        veredicto: { cumple: false, resumen: "no aplica: el diff está vacío", criterios: [] },
      }),
    ).toMatchObject({
      diff: null,
      estado: "sin corrección",
      veredicto: { cumple: false, criterios: [] },
    });
  });

  it("rechaza formas fuera del esquema real", () => {
    expect(parsearCorreccion({ ...respuestaReal, estado: "validada" })).toBeNull();
    expect(parsearCorreccion({ ...respuestaReal, tokens: 46 })).toBeNull();
    expect(parsearCorreccion({ ...respuestaReal, veredicto: "cumple los 3 criterios" })).toBeNull();
    expect(parsearCorreccion({ ...respuestaReal, diff: "" })).toBeNull();
  });
});

describe("solicitarCorreccion", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubEnv("NEXT_PUBLIC_API_URL", "https://api.test");
  });

  afterEach(() => vi.unstubAllEnvs());

  it("envía los datos del hallazgo al endpoint real y parsea la respuesta", async () => {
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify(respuestaReal), { status: 200 }),
    );

    await expect(solicitarCorreccion("proyecto 1", hallazgo)).resolves.toEqual({
      ok: true,
      correccion: respuestaReal,
    });
    expect(fetchMock).toHaveBeenCalledWith(
      new URL(
        "/proyectos/proyecto%201/hallazgos/hallazgo-1/correccion",
        "https://api.test",
      ),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({
          archivo: hallazgo.archivo,
          linea: hallazgo.linea,
          regla: hallazgo.regla,
          severidad: hallazgo.severidad,
        }),
      }),
    );
    const headers = new Headers(fetchMock.mock.calls[0]?.[1]?.headers);
    expect(headers.get("Authorization")).toBe("Bearer test-access-token");
    expect(headers.get("Content-Type")).toBe("application/json");
  });

  it("convierte el 403 HTTP en resultado de error sin lanzar excepción", async () => {
    const detail = "Para usar la IA primero acepta el envío al proveedor.";
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ detail }), {
        status: 403,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await expect(solicitarCorreccion("p-1", hallazgo)).resolves.toEqual({
      ok: false,
      status: 403,
      detail,
    });
  });

  it("rechaza respuesta exitosa que no cumple el contrato", async () => {
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ detail: "not a correction" }), { status: 200 }),
    );

    await expect(solicitarCorreccion("p-1", hallazgo)).resolves.toEqual({
      ok: false,
      status: null,
      detail: "La API devolvió una respuesta de corrección no válida.",
    });
  });
});

describe("resultadoErrorCorreccion", () => {
  it.each([
    [403, "Para usar la IA primero acepta el envío al proveedor."],
    [429, "Llegaste al límite de hoy; intenta mañana."],
    [503, "El servicio externo no respondió; lo demás sigue funcionando."],
  ])("conserva el detail oficial para HTTP %i", (status, detail) => {
    expect(resultadoErrorCorreccion(new ErrorApi(detail, status))).toEqual({
      ok: false,
      status,
      detail,
    });
  });

  it("convierte 404 en el mensaje de no disponible", () => {
    expect(resultadoErrorCorreccion(new ErrorApi("Not Found", 404))).toEqual({
      ok: false,
      status: 404,
      detail: "La propuesta de corrección aún no está disponible",
    });
  });

  it("da un mensaje claro cuando la API no responde", () => {
    expect(resultadoErrorCorreccion(new ErrorApi("Failed to fetch", null))).toEqual({
      ok: false,
      status: null,
      detail:
        "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
    });
  });
});

describe("etiquetaVeredicto", () => {
  it("muestra sin validar cuando el veredicto de A15 no cumple", () => {
    const correccion = parsearCorreccion({
      ...respuestaReal,
      veredicto: { ...respuestaReal.veredicto, cumple: false },
    });
    expect(correccion).not.toBeNull();
    if (!correccion) throw new Error("La fixture de A06/A15 debe ser válida.");

    expect(etiquetaVeredicto(correccion)).toBe("sin validar");
    expect(
      etiquetaVeredicto({
        ...correccion,
        estado: "sin corrección",
        veredicto: { ...correccion.veredicto, cumple: false },
      }),
    ).toBe("sin validar");
  });

  it("marca sin validar cuando diff es nulo y el veredicto no cumple", () => {
    const correccion = parsearCorreccion({
      ...respuestaReal,
      diff: null,
      estado: "sin corrección",
      veredicto: { cumple: false, resumen: "no aplica", criterios: [] },
    });
    expect(correccion).not.toBeNull();
    if (!correccion) throw new Error("La fixture sin diff debe ser válida.");

    expect(etiquetaVeredicto(correccion)).toBe("sin validar");
  });

  it("usa el resumen cuando el veredicto cumple aunque el estado de A06 sea distinto", () => {
    const correccion = parsearCorreccion({
      ...respuestaReal,
      estado: "sin corrección",
      veredicto: { ...respuestaReal.veredicto, cumple: true },
    });
    expect(correccion).not.toBeNull();
    if (!correccion) throw new Error("La fixture A06/A15 debe ser válida.");

    expect(etiquetaVeredicto(correccion)).toBe("cumple los 3 criterios");
    expect(etiquetaVeredicto(correccion)).not.toBe("sin validar");
  });

  it("muestra el veredicto cumplido cuando A06 devuelve un diff y A15 cumple", () => {
    const correccion = parsearCorreccion({
      ...respuestaReal,
      diff: respuestaReal.diff,
      estado: "sin validar",
      veredicto: { ...respuestaReal.veredicto, cumple: true },
    });
    expect(correccion).not.toBeNull();
    if (!correccion) throw new Error("La respuesta real de A06/A15 debe ser válida.");

    expect(correccion.diff).not.toBeNull();
    expect(correccion.veredicto.cumple).toBe(true);
    expect(etiquetaVeredicto(correccion)).toBe("cumple los 3 criterios");
  });
});
