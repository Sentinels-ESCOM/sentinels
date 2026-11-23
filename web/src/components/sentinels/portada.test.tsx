import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Portada } from "./portada";

// SP9-A22: «Qué revisa» tiene cuatro ejes; el cuarto, reglas de negocio y requerimientos, dice lo
// que el sistema hace y no promete que el código cumpla las reglas.
describe("Portada · Qué revisa", () => {
  const markup = renderToStaticMarkup(<Portada />);
  const seccion = markup.slice(markup.indexOf('id="que-revisa"'));

  it("muestra los cuatro ejes, el cuarto con su texto", () => {
    const ejes = [...seccion.matchAll(/<th scope="row"[^>]*>([^<]+)<\/th>/g)].map((m) => m[1]);
    expect(ejes).toEqual([
      "Buenas prácticas",
      "Seguridad",
      "Optimización",
      "Reglas de negocio y requerimientos",
    ]);
    expect(seccion).toContain(
      "Lee las reglas de negocio y los requerimientos funcionales que escribes en lenguaje natural, los ordena en una lista que tú revisas y, con IA, señala las líneas de tu código relacionadas con una regla.",
    );
  });

  it("no promete que el código cumpla las reglas", () => {
    expect(seccion).not.toMatch(/garantiza|verifica que tu código cumple|asegura que/i);
  });
});
