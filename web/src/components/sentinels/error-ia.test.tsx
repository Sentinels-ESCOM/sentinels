import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ErrorIa } from "./error-ia";

const MENSAJE_403 = "Para usar la IA primero acepta el envío al proveedor.";

describe("ErrorIa (SP7-A20)", () => {
  it("sin aceptación: dice que es por proyecto y lleva a aceptarla con regreso al hallazgo", () => {
    const markup = renderToStaticMarkup(
      <ErrorIa
        status={403}
        mensaje={MENSAJE_403}
        proyectoId="p-1"
        volver="/proyectos/p-1/analisis#hallazgo-H07"
      />,
    );

    expect(markup).toContain(MENSAJE_403);
    expect(markup).toContain(
      "La aceptación es por proyecto: la das una vez en este proyecto y en cada proyecto nuevo se vuelve a pedir.",
    );
    expect(markup).toContain("Ir a aceptar en este proyecto");
    expect(markup).toContain(
      'href="/proyectos/p-1/contexto?volver=%2Fproyectos%2Fp-1%2Fanalisis%23hallazgo-H07"',
    );
    expect(markup).toContain('data-estado="aviso"');
  });

  it.each([
    [429, "Llegaste al límite de consultas de IA de hoy."],
    [503, "El proveedor del modelo no respondió."],
    [null, "No se pudo conectar con la API."],
  ])("con el estado %s solo muestra el mensaje, sin botón de aceptar", (status, mensaje) => {
    const markup = renderToStaticMarkup(
      <ErrorIa status={status} mensaje={mensaje} proyectoId="p-1" volver="/proyectos/p-1/analisis" />,
    );

    expect(markup).toContain(mensaje);
    expect(markup).not.toContain("Ir a aceptar");
    expect(markup).not.toContain("es por proyecto");
    expect(markup).toContain('data-estado="error"');
  });
});
