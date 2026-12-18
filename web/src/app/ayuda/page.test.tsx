import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import PaginaAyuda from "./page";
import { BotonBorrarProyecto } from "@/components/boton-borrar-proyecto";

// S043-P2: «Cómo se usa» abre de verdad, con los 5 pasos del flujo y los límites.
describe("/ayuda", () => {
  it("muestra los cinco pasos en orden y los límites", () => {
    const markup = renderToStaticMarkup(<PaginaAyuda />);

    const orden = ["Crea un proyecto", "Sube tu código", "Analiza", "Revisa los hallazgos", "Pide una explicación o una alternativa"];
    const posiciones = orden.map((titulo) => markup.indexOf(titulo));
    expect(posiciones.every((p) => p >= 0)).toBe(true);
    expect([...posiciones].sort((a, b) => a - b)).toEqual(posiciones);
    expect(markup).toContain("hasta 5 MB, 200 archivos y 20 MB");
    expect(markup).toContain("la ejecución aislada no está activa en esta versión (ADR-0003)");
    expect(markup.toLowerCase()).not.toContain("próximamente");
  });
});

describe("«Borrar proyecto» en la lista", () => {
  it("el disparador es un botón fantasma, no uno relleno destructivo", () => {
    const markup = renderToStaticMarkup(
      <BotonBorrarProyecto projectId="p1" projectName="Punto de venta" onDeleted={() => {}} />,
    );

    expect(markup).toContain('data-variant="fantasma"');
    expect(markup).not.toContain('data-variant="destructivo"');
    expect(markup).toContain("Borrar proyecto «Punto de venta»");
  });
});
