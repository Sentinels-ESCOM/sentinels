import { describe, it, expect, vi, beforeEach } from "vitest";
import {
  probarReglaEnProyecto,
  formatearTokens,
  ESTADOS_DISEÑO,
} from "./reglas-probar";
import { apiFetch } from "@/lib/api";

vi.mock("@/lib/api", () => ({
  apiFetch: vi.fn(),
}));

describe("reglas-probar (SP6-A18)", () => {
  const proyectoId = "p-12345";

  beforeEach(() => {
    vi.mocked(apiFetch).mockReset();
  });

  describe("Validación local de entrada", () => {
    it("rechaza regla vacía con 422 sin llamar a la API", async () => {
      const res = await probarReglaEnProyecto(proyectoId, "   ");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(422);
        expect(res.tipo).toBe("no-procesable");
        expect(res.texto).toContain("vacía");
      }
      expect(apiFetch).not.toHaveBeenCalled();
    });

    it("rechaza regla de más de 300 caracteres con 422 sin llamar a la API", async () => {
      const reglaLarga = "a".repeat(301);
      const res = await probarReglaEnProyecto(proyectoId, reglaLarga);
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(422);
        expect(res.tipo).toBe("no-procesable");
        expect(res.texto).toContain("300");
      }
      expect(apiFetch).not.toHaveBeenCalled();
    });
  });

  describe("Llamada exitosa a la API", () => {
    it("devuelve coincidencias y metadatos cuando la API responde 200", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            coincidencias: [
              {
                archivo: "ventas/descuentos.py",
                linea: 42,
                razon: "aplicar_descuento() no verifica autorización.",
              },
            ],
            modelo: "gemini-3.5-flash-lite",
            version: "1.0.0",
            tokens: 2104,
            archivos_revisados: 5,
            archivos_omitidos: 0,
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(
        proyectoId,
        "Todo descuento mayor al 20 % pide autorización."
      );

      expect(res.ok).toBe(true);
      if (res.ok) {
        expect(res.coincidencias).toHaveLength(1);
        expect(res.coincidencias[0].archivo).toBe("ventas/descuentos.py");
        expect(res.coincidencias[0].linea).toBe(42);
        expect(res.modelo).toBe("gemini-3.5-flash-lite");
        expect(res.tokens).toBe(2104);
        expect(res.archivos_revisados).toBe(5);
        expect(res.archivos_omitidos).toBe(0);
      }
      expect(apiFetch).toHaveBeenCalledWith(
        `/proyectos/${proyectoId}/reglas/probar`,
        expect.objectContaining({
          method: "POST",
          body: JSON.stringify({
            regla: "Todo descuento mayor al 20 % pide autorización.",
          }),
        })
      );
    });

    it("maneja respuesta con cero coincidencias", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            coincidencias: [],
            modelo: "gemini-3.5-flash-lite",
            version: "1.0.0",
            tokens: 1500,
          }),
          { status: 200, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla estricta");
      expect(res.ok).toBe(true);
      if (res.ok) {
        expect(res.coincidencias).toEqual([]);
      }
    });
  });

  describe("Mapeo de estados de error (Estados.dc.html)", () => {
    it("mapea 403 a falta de aceptación con botón de revisar y aceptar", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({ detail: "Falta la aceptación vigente de uso de IA." }),
          { status: 403, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(403);
        expect(res.tipo).toBe("sin-aceptacion");
        expect(res.titulo).toBe(ESTADOS_DISEÑO["403"].titulo);
        expect(res.boton).toBe("Revisar y aceptar");
      }
    });

    it("mapea 429 a cuota agotada", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({ detail: "Ya usaste tus consultas de hoy." }),
          { status: 429, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(429);
        expect(res.tipo).toBe("cuota-agotada");
        expect(res.titulo).toBe(ESTADOS_DISEÑO["429"].titulo);
      }
    });

    it("mapea 503 a servicio de IA no respondió con botón reintentar", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({ detail: "El proveedor del modelo no contestó." }),
          { status: 503, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(503);
        expect(res.tipo).toBe("servicio-ia");
        expect(res.titulo).toBe(ESTADOS_DISEÑO["503"].titulo);
        expect(res.boton).toBe("Reintentar");
      }
    });

    it("mapea 422 de la API con detalle de sin analizables", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            detail: "El proyecto no tiene archivos analizables para probar la regla.",
          }),
          { status: 422, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(422);
        expect(res.tipo).toBe("no-procesable");
        expect(res.texto).toBe(
          "El proyecto no tiene archivos analizables para probar la regla."
        );
      }
    });

    it("mapea error de red (TypeError) al estado de red con botón de reintentar", async () => {
      vi.mocked(apiFetch).mockRejectedValueOnce(new TypeError("Failed to fetch"));

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBeNull();
        expect(res.tipo).toBe("red");
        expect(res.titulo).toBe(ESTADOS_DISEÑO.red.titulo);
        expect(res.boton).toBe("Reintentar");
      }
    });

    it("lee el mensaje del formato {codigo, mensaje} de la API (SP10-A17.1, PA-036.4)", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            codigo: "cuota_agotada",
            mensaje: "Se agotaron las consultas de IA asignadas para el día de hoy.",
          }),
          { status: 429, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(429);
        expect(res.tipo).toBe("cuota-agotada");
        expect(res.codigo).toBe("cuota_agotada");
        expect(res.texto).toBe(
          "Se agotaron las consultas de IA asignadas para el día de hoy."
        );
      }
    });

    it("prioriza mensaje sobre detail si ambos están presentes en el payload", async () => {
      vi.mocked(apiFetch).mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            codigo: "sin_aceptacion",
            mensaje: "Falta el consentimiento de envío a la IA.",
            detail: "Internal detail string",
          }),
          { status: 403, headers: { "Content-Type": "application/json" } }
        )
      );

      const res = await probarReglaEnProyecto(proyectoId, "Regla de prueba");
      expect(res.ok).toBe(false);
      if (!res.ok) {
        expect(res.status).toBe(403);
        expect(res.codigo).toBe("sin_aceptacion");
        expect(res.texto).toBe("Falta el consentimiento de envío a la IA.");
      }
    });
  });

  describe("formatearTokens", () => {
    it("formatea entero con separadores de miles", () => {
      expect(formatearTokens(2104)).toBe("2,104 tokens");
    });

    it("formatea objeto con total", () => {
      expect(formatearTokens({ total: 3500 })).toBe("3,500 tokens");
    });

    it("suma entradas de objeto si no tiene total", () => {
      expect(formatearTokens({ prompt: 1000, completion: 500 })).toBe("1,500 tokens");
    });
  });
});
