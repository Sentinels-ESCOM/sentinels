import { describe, expect, it } from "vitest";
import { obtenerTextoRetorno, sanitizarRutaRetorno } from "@/lib/navegacion";

describe("sanitizarRutaRetorno (SP5-A13.2 / Open Redirect Prevention)", () => {
  const fallback = "/proyectos/p-1";

  it("acepta rutas internas válidas del proyecto", () => {
    expect(sanitizarRutaRetorno("/proyectos/p-1", fallback)).toBe("/proyectos/p-1");
    expect(sanitizarRutaRetorno("/proyectos/p-1/analisis", fallback)).toBe(
      "/proyectos/p-1/analisis",
    );
    expect(sanitizarRutaRetorno("/proyectos", fallback)).toBe("/proyectos");
  });

  it("acepta rutas internas con fragmento de hash al hallazgo", () => {
    expect(sanitizarRutaRetorno("/proyectos/p-1#H01", fallback)).toBe("/proyectos/p-1#H01");
    expect(sanitizarRutaRetorno("/proyectos/p-1/analisis#hallazgo-123", fallback)).toBe(
      "/proyectos/p-1/analisis#hallazgo-123",
    );
  });

  it("acepta rutas internas con parámetros de búsqueda", () => {
    expect(sanitizarRutaRetorno("/proyectos/p-1?tab=analisis", fallback)).toBe(
      "/proyectos/p-1?tab=analisis",
    );
    expect(sanitizarRutaRetorno("/proyectos/p-1?regla=RF-07#H01", fallback)).toBe(
      "/proyectos/p-1?regla=RF-07#H01",
    );
  });

  it("rechaza URLs absolutas externas (http/https)", () => {
    expect(sanitizarRutaRetorno("https://evil.com", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("http://malicioso.org/phishing", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("https://google.com/test", fallback)).toBe(fallback);
  });

  it("rechaza URLs relativas al protocolo (//)", () => {
    expect(sanitizarRutaRetorno("//evil.com", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("//evil.com/proyectos", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("///evil.com", fallback)).toBe(fallback);
  });

  it("rechaza trucos de barra invertida (/\\ y \\)", () => {
    expect(sanitizarRutaRetorno("/\\evil.com", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("\\evil.com", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("/proyectos\\evil", fallback)).toBe(fallback);
  });

  it("rechaza esquemas javascript y data", () => {
    expect(sanitizarRutaRetorno("javascript:alert(document.cookie)", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("data:text/html,<script>alert(1)</script>", fallback)).toBe(
      fallback,
    );
    expect(sanitizarRutaRetorno("/javascript:alert(1)", fallback)).toBe(fallback);
  });

  it("retorna fallback ante valores vacíos, nulos o no válidos", () => {
    expect(sanitizarRutaRetorno("", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("   ", fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno(null, fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno(undefined, fallback)).toBe(fallback);
    expect(sanitizarRutaRetorno("sin-barra-inicial", fallback)).toBe(fallback);
  });

  it("usa /proyectos como fallback por defecto si no se especifica", () => {
    expect(sanitizarRutaRetorno("https://evil.com")).toBe("/proyectos");
    expect(sanitizarRutaRetorno(null)).toBe("/proyectos");
  });
});

describe("obtenerTextoRetorno", () => {
  it("muestra 'Volver al hallazgo' cuando la ruta apunta a un hallazgo", () => {
    expect(obtenerTextoRetorno("/proyectos/p-1#H01")).toBe("Volver al hallazgo");
    expect(obtenerTextoRetorno("/proyectos/p-1#hallazgo-1")).toBe("Volver al hallazgo");
    expect(obtenerTextoRetorno("/proyectos/p-1/hallazgos/H01")).toBe("Volver al hallazgo");
  });

  it("muestra 'Volver al proyecto' para otras rutas del proyecto", () => {
    expect(obtenerTextoRetorno("/proyectos/p-1")).toBe("Volver al proyecto");
    expect(obtenerTextoRetorno("/proyectos/p-1/analisis")).toBe("Volver al proyecto");
    expect(obtenerTextoRetorno("/proyectos")).toBe("Volver al proyecto");
  });
});
