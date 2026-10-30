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
