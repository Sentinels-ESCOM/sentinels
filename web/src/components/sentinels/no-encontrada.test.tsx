import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ContenidoNoEncontrada } from "./no-encontrada";

// S033-P3 (SP8-A31, design/pantallas/sp08 §8). Esperados escritos a mano.
describe("ContenidoNoEncontrada", () => {
  it("dice «No encontramos esta página» y ofrece «Ir al inicio» y «Ver proyectos»", () => {
    const markup = renderToStaticMarkup(<ContenidoNoEncontrada conSesion />);

    expect(markup).toContain("Error 404");
    expect(markup).toContain("No encontramos esta página");
    expect(markup).toContain("Puede que el proyecto se haya borrado o que el enlace esté incompleto.");
    expect(markup).toMatch(/<a\b[^>]*href="\/inicio"[^>]*>Ir al inicio<\/a>/);
    expect(markup).toMatch(/<a\b[^>]*href="\/proyectos"[^>]*>Ver proyectos<\/a>/);
  });

  it("sin sesión, «Ir al inicio» lleva a la portada", () => {
    const markup = renderToStaticMarkup(<ContenidoNoEncontrada conSesion={false} />);

    expect(markup).toMatch(/<a\b[^>]*href="\/"[^>]*>Ir al inicio<\/a>/);
  });
});
