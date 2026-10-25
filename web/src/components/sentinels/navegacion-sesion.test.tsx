import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { NavegacionSesion } from "./navegacion-sesion";

describe("NavegacionSesion", () => {
  it("deja Proyectos como enlace y Ajustes deshabilitado, sin destino navegable", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/proyectos" />);

    expect(markup).toContain('href="/proyectos"');
    expect(markup).toContain('aria-current="page"');
    expect(markup).toMatch(/<span[^>]*aria-disabled="true"[^>]*title="Disponible próximamente"/);
    expect(markup).not.toMatch(/<a[^>]*>Ajustes<\/a>/);
  });

  it("no permite activar Ajustes con teclado porque no es un enlace enfocable", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/proyectos/123" />);

    expect(markup).toContain('aria-disabled="true"');
    expect(markup).not.toContain('href="/ajustes"');
    expect(markup).toContain('href="/proyectos"');
    expect(markup).toContain("focus-visible:outline-(--barra-foco)");
  });
});
