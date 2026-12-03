import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ContenidoPie } from "./pie";

// S033-P5 (ajuste de la auditoría de P3): con sesión, «/» redirige al inicio, así que «Qué revisa»
// no se muestra; sin sesión lleva a la sección de la portada. S043-P2: nada dice «próximamente».
describe("ContenidoPie", () => {
  it("con sesión, «Qué revisa» no se muestra ni deshabilitado", () => {
    const markup = renderToStaticMarkup(<ContenidoPie motor="0.1.0" conSesion />);

    expect(markup).not.toContain("Qué revisa");
    expect(markup).not.toContain('href="/#que-revisa"');
  });

  it("«Cómo se usa» lleva a /ayuda y no queda nada «Próximamente»", () => {
    for (const conSesion of [true, false]) {
      const markup = renderToStaticMarkup(<ContenidoPie motor="0.1.0" conSesion={conSesion} />);

      expect(markup).toMatch(/<a\b[^>]*href="\/ayuda"[^>]*>Cómo se usa<\/a>/);
      expect(markup.toLowerCase()).not.toContain("próximamente");
      expect(markup).not.toContain("Privacidad");
    }
  });

  it("sin sesión, «Qué revisa» lleva a la portada", () => {
    const markup = renderToStaticMarkup(<ContenidoPie motor="0.1.0" />);

    expect(markup).toMatch(/<a\b[^>]*href="\/#que-revisa"[^>]*>Qué revisa<\/a>/);
  });

  it("muestra la versión del motor que llega de la API", () => {
    expect(renderToStaticMarkup(<ContenidoPie motor="0.1.0" />)).toContain("motor 0.1.0");
  });
});
