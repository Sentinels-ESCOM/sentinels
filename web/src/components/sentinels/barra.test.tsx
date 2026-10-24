import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Barra } from "./barra";

describe("Barra", () => {
  it("muestra el nombre del sistema y el correo de la sesión", () => {
    const markup = renderToStaticMarkup(
      <Barra correo="jorge@example.test" onSalir={() => undefined} />,
    );

    expect(markup).toContain("Sentinels");
    expect(markup).toContain("jorge@example.test");
  });
});
