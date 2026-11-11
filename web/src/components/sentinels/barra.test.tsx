import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Barra, MENU_CUENTA } from "./barra";

describe("Barra", () => {
  it("muestra el nombre del sistema y el correo de la sesión", () => {
    const markup = renderToStaticMarkup(
      <Barra correo="jorge@example.test" onSalir={() => undefined} />,
    );

    expect(markup).toContain("Sentinels");
    expect(markup).toContain("jorge@example.test");
  });

  // S033-P3 (SP8-A31, design/pantallas/sp08 §6): «Sentinels» es un enlace al inicio.
  it("con sesión, el logo es un enlace a /inicio con su aria-label", () => {
    const markup = renderToStaticMarkup(<Barra correo="ana@example.test" onSalir={() => undefined} />);
    const logo = markup.match(/<a\b[^>]*aria-label="Sentinels, ir al inicio"[^>]*>/)?.[0];

    expect(logo).toBeDefined();
    expect(logo).toContain('href="/inicio"');
  });

  it("sin sesión, el logo es un enlace a la portada /", () => {
    const markup = renderToStaticMarkup(<Barra />);
    const logo = markup.match(/<a\b[^>]*aria-label="Sentinels, ir al inicio"[^>]*>/)?.[0];

    expect(logo).toBeDefined();
    expect(logo).toContain('href="/"');
    expect(logo).not.toContain('href="/inicio"');
  });

  it("muestra en el menú solo la cuenta, Ajustes y Salir, sin el selector de tema", () => {
    const markup = renderToStaticMarkup(
      <Barra correo="jorge@example.test" onSalir={() => undefined} />,
    );

    expect(MENU_CUENTA).toEqual({
      titulo: "Sesión iniciada como",
      ajustes: "Ajustes",
      salir: "Salir",
    });
    expect(markup).toContain("jorge@example.test");
    expect(markup).not.toContain("Tema");
    expect(markup).not.toContain("Claro");
    expect(markup).not.toContain("Oscuro");
    expect(markup).not.toContain("Sistema");
  });
});
