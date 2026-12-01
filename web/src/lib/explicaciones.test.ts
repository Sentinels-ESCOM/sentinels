import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiFetch } from "@/lib/api";
import { enlaceParaResolver, solicitarExplicacion } from "@/lib/explicaciones";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

vi.mock("@/lib/api", () => ({ apiFetch: vi.fn() }));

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

function respuesta(payload: unknown, status: number): Response {
  return new Response(JSON.stringify(payload), { status });
}

describe("solicitarExplicacion", () => {
  beforeEach(() => {
    vi.mocked(apiFetch).mockReset();
  });

  it("devuelve la explicación del proveedor en una respuesta exitosa", async () => {
    vi.mocked(apiFetch).mockResolvedValue(
      respuesta({
        explicacion: "La regla detectó el nombre de función.",
        modelo: "gemini-flash",
        version: "1.0",
        estado: "sin validar",
        tokens: { total: 30 },
        contexto_usado: [],
      }, 200),
    );

    await expect(solicitarExplicacion("proyecto-1", hallazgo)).resolves.toEqual({
      ok: true,
      explicacion: {
        texto: "La regla detectó el nombre de función.",
        modelo: "gemini-flash",
        version: "1.0",
      },
    });
    expect(apiFetch).toHaveBeenCalledWith(
      "/proyectos/proyecto-1/hallazgos/hallazgo-1/explicacion",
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
  });

  it.each([
    [403, "Para usar la IA primero acepta el envío al proveedor.", "sin_aceptacion"],
    [429, "Llegaste al límite de hoy; intenta mañana.", "sin_cuota"],
    [503, "El servicio externo no respondió; lo demás sigue funcionando.", "error_interno"],
  ])("conserva el detail que devuelve la API para HTTP %i", async (status, detail, codigo) => {
    vi.mocked(apiFetch).mockResolvedValue(respuesta({ detail }, status));

    await expect(solicitarExplicacion("proyecto-1", hallazgo)).resolves.toEqual({
      ok: false,
      status,
      detail,
      estadoError: { codigo, mensajeRespaldo: detail },
    });
  });

  it("lee el mensaje del formato {codigo, mensaje} de la API (SP10-A17.1, PA-036.4)", async () => {
    vi.mocked(apiFetch).mockResolvedValue(
      respuesta(
        {
          codigo: "ia_no_responde",
          mensaje: "El proveedor del modelo no contestó en el tiempo esperado.",
        },
        503
      )
    );

    const res = await solicitarExplicacion("proyecto-1", hallazgo);
    expect(res.ok).toBe(false);
    if (!res.ok) {
      expect(res.status).toBe(503);
      expect(res.detail).toBe(
        "El proveedor del modelo no contestó en el tiempo esperado."
      );
      expect(res.estadoError.codigo).toBe("ia_no_responde");
      expect(res.estadoError.mensajeRespaldo).toBe(
        "El proveedor del modelo no contestó en el tiempo esperado."
      );
    }
  });

  it("prioriza mensaje sobre detail en solicitarExplicacion si ambos vienen en el error", async () => {
    vi.mocked(apiFetch).mockResolvedValue(
      respuesta(
        {
          codigo: "sin_cuota",
          mensaje: "Has alcanzado el límite diario de 20 consultas.",
          detail: "Error 429 Too Many Requests",
        },
        429
      )
    );

    const res = await solicitarExplicacion("proyecto-1", hallazgo);
    expect(res.ok).toBe(false);
    if (!res.ok) {
      expect(res.status).toBe(429);
      expect(res.detail).toBe("Has alcanzado el límite diario de 20 consultas.");
      expect(res.estadoError.codigo).toBe("sin_cuota");
    }
  });

  it("devuelve un mensaje claro en español si falla la conexión", async () => {
    vi.mocked(apiFetch).mockRejectedValue(new TypeError("Failed to fetch"));

    const resultado = await solicitarExplicacion("proyecto-1", hallazgo);

    expect(resultado).toEqual({
      ok: false,
      status: null,
      detail:
        "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
      estadoError: {
        codigo: "sin_respuesta",
        mensajeRespaldo: "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
      },
    });
    expect(JSON.stringify(resultado)).not.toContain("Failed to fetch");
  });
});

describe("enlaceParaResolver", () => {
  it("lleva a la pantalla de aceptación cuando la API responde 403", () => {
    expect(enlaceParaResolver(403, "p-1")).toEqual({
      href: "/proyectos/p-1/contexto",
      texto: "Ir a aceptar en este proyecto",
    });
  });

  it("incluye el parámetro volver cuando se proporciona origen (SP5-A13.2)", () => {
    expect(enlaceParaResolver(403, "p-1", "/proyectos/p-1#H01")).toEqual({
      href: "/proyectos/p-1/contexto?volver=%2Fproyectos%2Fp-1%23H01",
      texto: "Ir a aceptar en este proyecto",
    });
  });

  it.each([429, 503, 404, null])("no ofrece enlace para el estado %s", (status) => {
    expect(enlaceParaResolver(status, "p-1")).toBeNull();
  });
});
