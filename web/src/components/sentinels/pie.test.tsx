import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ContenidoPie } from "./pie";

// S033-P5 (ajuste de la auditoría de P3): con sesión, «/» redirige al inicio, así que «Qué revisa»
// queda deshabilitado «Próximamente»; sin sesión lleva a la sección de la portada.
describe("ContenidoPie", () => {
  it("con sesión, «Qué revisa» está deshabilitado con «Próximamente»", () => {
    const markup = renderToStaticMarkup(<ContenidoPie motor="0.1.0" conSesion />);

    expect(markup).toMatch(/<span aria-disabled="true" title="Próximamente"[^>]*>Qué revisa/);
    expect(markup).not.toContain('href="/#que-revisa"');
  });

  it("sin sesión, «Qué revisa» lleva a la portada", () => {
    const markup = renderToStaticMarkup(<ContenidoPie motor="0.1.0" />);

    expect(markup).toMatch(/<a\b[^>]*href="\/#que-revisa"[^>]*>Qué revisa<\/a>/);
  });

  it("muestra la versión del motor que llega de la API", () => {
    expect(renderToStaticMarkup(<ContenidoPie motor="0.1.0" />)).toContain("motor 0.1.0");
  });
});
