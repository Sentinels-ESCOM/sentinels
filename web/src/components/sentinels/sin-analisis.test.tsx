import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { motivoSinAnalizar, SinAnalisis } from "./sin-analisis";

// S042-P3 (e, T05.6): un proyecto sin código se quedaba sin salida en el tablero y en el reporte.
describe("SinAnalisis", () => {
  it("ofrece «Subir código» con el enlace a la página del proyecto", () => {
    const html = renderToStaticMarkup(<SinAnalisis proyectoId="p-123" />);
    expect(html).toContain("Este proyecto todavía no se ha analizado.");
    const enlace = html.match(/<a\b[^>]*>Subir código<\/a>/)?.[0] ?? "";
    expect(enlace).toContain('href="/proyectos/p-123"');
  });

  it("si se sabe que no hay código que analizar, lo dice", () => {
    const html = renderToStaticMarkup(<SinAnalisis proyectoId="p-123" hayCodigo={false} />);
    expect(html).toContain("El proyecto todavía no tiene código que se pueda analizar.");
    expect(html).toContain('href="/proyectos/p-123"');
  });
});

describe("motivoSinAnalizar", () => {
  it("con 0 archivos analizables da el motivo; con alguno o sin saberlo, nada", () => {
    expect(motivoSinAnalizar(0)).toBe(
      "Sube código para poder analizar: el proyecto no tiene archivos que se puedan analizar.",
    );
    expect(motivoSinAnalizar(3)).toBeNull();
    expect(motivoSinAnalizar(null)).toBeNull();
  });
});
