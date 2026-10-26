import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { NavegacionSesion } from "./navegacion-sesion";

function obtenerEnlace(markup: string, etiqueta: string): string {
  const enlace = markup.match(new RegExp(`<a\\b[^>]*>${etiqueta}</a>`))?.[0];
  if (!enlace) throw new Error(`No se encontró el enlace «${etiqueta}».`);
  return enlace;
}

describe("NavegacionSesion", () => {
  it("muestra Ajustes como enlace enfocable a /ajustes con foco visible", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/proyectos" />);
    const enlaceAjustes = obtenerEnlace(markup, "Ajustes");

    expect(enlaceAjustes).toContain('href="/ajustes"');
    expect(enlaceAjustes).toContain("focus-visible:outline-(--barra-foco)");
    expect(enlaceAjustes).not.toContain('tabindex="-1"');
  });

  it("marca Ajustes como la página actual en /ajustes", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/ajustes" />);
    const enlaceAjustes = obtenerEnlace(markup, "Ajustes");

    expect(enlaceAjustes).toContain('href="/ajustes"');
    expect(enlaceAjustes).toContain('aria-current="page"');
  });

  it("mantiene Proyectos como enlace enfocable y marca sus rutas actuales", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/proyectos/123" />);
    const enlaceProyectos = obtenerEnlace(markup, "Proyectos");
    const enlaceAjustes = obtenerEnlace(markup, "Ajustes");

    expect(enlaceProyectos).toContain('href="/proyectos"');
    expect(enlaceProyectos).toContain('aria-current="page"');
    expect(enlaceProyectos).toContain("focus-visible:outline-(--barra-foco)");
    expect(enlaceAjustes).toContain('href="/ajustes"');
  });
});
