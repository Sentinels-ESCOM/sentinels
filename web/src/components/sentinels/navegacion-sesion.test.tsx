import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { MenuSesionTelefono, NavegacionSesion } from "./navegacion-sesion";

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

  // S033-P3 (SP8-A31): «Inicio · Proyectos · Ajustes», con aria-current en la activa.
  it("en /inicio marca Inicio como la página actual y a los otros no", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/inicio" />);
    const inicio = obtenerEnlace(markup, "Inicio");

    expect(inicio).toContain('href="/inicio"');
    expect(inicio).toContain('aria-current="page"');
    expect(obtenerEnlace(markup, "Proyectos")).not.toContain("aria-current");
    expect(obtenerEnlace(markup, "Ajustes")).not.toContain("aria-current");
  });

  it("pone Inicio antes de Proyectos y de Ajustes, y no lo marca en /proyectos", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/proyectos" />);

    expect(markup.indexOf(">Inicio<")).toBeLessThan(markup.indexOf(">Proyectos<"));
    expect(markup.indexOf(">Proyectos<")).toBeLessThan(markup.indexOf(">Ajustes<"));
    expect(obtenerEnlace(markup, "Inicio")).not.toContain("aria-current");
  });

  it("en el teléfono ofrece un botón de menú de 44 px que solo se ve bajo 640 px", () => {
    // S033-P5: el menú del teléfono es su propio componente (va al final de la barra).
    const markup = renderToStaticMarkup(<MenuSesionTelefono ruta="/inicio" correo="ana@example.test" />);
    const boton = markup.match(/<button\b[^>]*aria-label="Menú"[^>]*>/)?.[0];

    expect(boton).toBeDefined();
    expect(boton).toContain("size-11");
    expect(boton).toContain("sm:hidden");
  });

  it("la navegación de escritorio se esconde bajo 640 px", () => {
    const markup = renderToStaticMarkup(<NavegacionSesion ruta="/inicio" />);

    expect(markup).toMatch(/<nav aria-label="Navegación principal" class="hidden sm:block">/);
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
