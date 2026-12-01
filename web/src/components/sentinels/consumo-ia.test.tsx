import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ConsumoIa } from "./consumo-ia";

describe("ConsumoIa (S042-P3, T09.7)", () => {
  it("mientras no se conoce el límite real, el texto no trae ningún número inventado", () => {
    const html = renderToStaticMarkup(<ConsumoIa />);
    expect(html).toContain("Usa 1 de tus consultas de IA del día.");
    expect(html).not.toContain("20");
  });

  it("acepta clases extra sin perder las suyas", () => {
    const html = renderToStaticMarkup(<ConsumoIa className="basis-full" />);
    expect(html).toContain("text-meta");
    expect(html).toContain("basis-full");
  });
});
