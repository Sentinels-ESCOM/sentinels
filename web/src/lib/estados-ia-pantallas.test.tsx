import { beforeEach, describe, expect, it, vi } from "vitest";
import { afirmarEstadoErrorDeDiseno, renderEstadoConsultandoIa, renderEstadoError } from "@/components/sentinels/estados-ia.test-utils";
import { unaAlternativa } from "@/lib/__fixtures__/alternativas";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

const apiMock = vi.hoisted(() => ({
  request: vi.fn<(path: string, init?: RequestInit) => Promise<Response>>(),
}));

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  const mensajeSinConexion =
    "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";

  return {
    ...actual,
    apiFetch: (...args: Parameters<typeof actual.apiFetch>) => apiMock.request(...args),
    apiJson: async (...args: Parameters<typeof actual.apiJson>) => {
      let respuesta: Response;
      try {
        respuesta = await apiMock.request(...args);
      } catch (error) {
        if (error instanceof TypeError) {
          throw new actual.ErrorApi(mensajeSinConexion, null);
        }
        throw error;
      }
      return actual.leerRespuesta(respuesta);
    },
  };
});

import { solicitarAlternativas } from "@/lib/alternativas";
import { solicitarExplicacion } from "@/lib/explicaciones";
import { solicitarResumen } from "@/lib/resumen";

const hallazgo: Hallazgo = {
  id: "hallazgo-1",
  archivo: "src/ejemplo.py",
  linea: 12,
  regla: "regla-ejemplo",
  rf: "RF-01",
  severidad: "media",
  mensaje: "La entrada debe normalizarse antes de usarla.",
  instrumento: { nombre: "regla propia", version: "1.0" },
  estado: "detectado por regla",
  version_motor: "motor-1",
};

function respuesta(payload: unknown, status = 200): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function diferida<T>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>((resolver) => {
    resolve = resolver;
  });
  return { promise, resolve };
}

const pantallas = [
  {
    nombre: "explicación del hallazgo",
    solicitar: () => solicitarExplicacion("proyecto-1", hallazgo),
    exito: {
      explicacion: "Explicación de prueba.",
      modelo: "modelo-prueba",
      version: "1",
      estado: "sin validar",
    },
  },
  {
    nombre: "alternativas de corrección",
    solicitar: () => solicitarAlternativas("proyecto-1", hallazgo),
    exito: unaAlternativa,
  },
  {
    nombre: "resumen del diagnóstico",
    solicitar: () => solicitarResumen("proyecto-1", "analisis-1"),
    exito: {
      resumen: "Resumen de prueba.",
      prioridad: [],
      modelo: "modelo-prueba",
      version: "1",
      tokens: {},
    },
  },
] as const;

const fallos = [
  { nombre: "API apagada", codigo: "sin_respuesta", tipo: "red" },
  { nombre: "respuesta 503", codigo: "error_interno", tipo: "http", status: 503 },
  { nombre: "respuesta 429", codigo: "sin_cuota", tipo: "http", status: 429 },
] as const;

describe.each(pantallas)("estados de $nombre (SP8-A16.1)", ({ solicitar, exito }) => {
  beforeEach(() => {
    apiMock.request.mockReset();
  });

  it("muestra el estado del diseño mientras la respuesta de la IA sigue pendiente", async () => {
    const pendiente = diferida<Response>();
    apiMock.request.mockReturnValueOnce(pendiente.promise);

    const resultadoPendiente = solicitar();
    expect(apiMock.request).toHaveBeenCalledTimes(1);

    const markup = renderEstadoConsultandoIa();
    expect(markup).toContain('role="status"');
    expect(markup).toContain("Consultando a la IA…");
    expect(markup).toContain(
      "Puede tardar hasta un minuto. Mientras tanto puedes seguir revisando lo que detectó el motor.",
    );

    pendiente.resolve(respuesta(exito));
    await expect(resultadoPendiente).resolves.toMatchObject({ ok: true });
  });

  it.each(fallos)("muestra el estado de diseño para $nombre", async (fallo) => {
    if (fallo.tipo === "red") {
      apiMock.request.mockRejectedValueOnce(new TypeError("Failed to fetch"));
    } else {
      apiMock.request.mockResolvedValueOnce(
        respuesta(fallo.status === 429 ? { detail: "Se alcanzó la cuota." } : {}, fallo.status),
      );
    }

    const resultado = await solicitar();
    expect(apiMock.request).toHaveBeenCalledTimes(1);
    expect(resultado.ok).toBe(false);
    if (resultado.ok) throw new Error("Se esperaba un error de API.");
    expect(resultado.estadoError.codigo).toBe(fallo.codigo);
    afirmarEstadoErrorDeDiseno(renderEstadoError(resultado.estadoError), fallo.codigo);
  });
});
