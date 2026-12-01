import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ListaVaciaTablero } from "./hallazgos-tablero";

// S042-P3 (f, T06.3): un análisis con 0 hallazgos decía «Ningún hallazgo coincide con los
// filtros» y ofrecía «Quitar filtros», aunque no había ningún filtro puesto.
const sinAccion = () => undefined;

describe("ListaVaciaTablero", () => {
  it("si el análisis no tiene hallazgos lo dice, sin «Quitar filtros»", () => {
    const html = renderToStaticMarkup(
      <ListaVaciaTablero totalDelAnalisis={0} onQuitarFiltros={sinAccion} />,
    );
    expect(html).toContain("Este análisis no tiene hallazgos.");
    expect(html).not.toContain("Quitar filtros");
    expect(html).not.toContain("coincide con los filtros");
    expect(html).not.toContain("<button");
  });

  it("si hay hallazgos pero los filtros los esconden, ofrece quitarlos", () => {
    const html = renderToStaticMarkup(
      <ListaVaciaTablero totalDelAnalisis={12} onQuitarFiltros={sinAccion} />,
    );
    expect(html).toContain("Ningún hallazgo coincide con los filtros y la búsqueda.");
    expect(html).toContain("Quitar filtros");
    expect(html).not.toContain("Este análisis no tiene hallazgos.");
  });
});
