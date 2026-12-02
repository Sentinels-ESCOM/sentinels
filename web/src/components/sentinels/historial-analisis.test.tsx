import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { PresentacionHistorial } from "./historial-analisis";

// Esperados escritos a mano antes de correr las pruebas.
const DOS = [
  { id: "a2", total: 3, creado_en: "2026-11-11T20:00:00Z" },
  { id: "a1", total: 2, creado_en: "2026-11-10T20:00:00Z" },
];

describe("PresentacionHistorial", () => {
  it("sin análisis dice que todavía no hay", () => {
    expect(renderToStaticMarkup(<PresentacionHistorial lista={[]} comparacion={null} />))
      .toContain("todavía no tiene análisis");
  });

  it("con un solo análisis pide analizar otra vez", () => {
    expect(renderToStaticMarkup(<PresentacionHistorial lista={[DOS[0]]} comparacion={null} />))
      .toContain("Analiza otra vez para comparar");
  });

  it("con dos análisis muestra la lista y los botones a y b", () => {
    const m = renderToStaticMarkup(<PresentacionHistorial lista={DOS} comparacion={null} />);
    expect(m).toContain("Usar como a");
    expect(m).toContain("Usar como b");
    expect(m).toContain("Comparar");
  });

  it("muestra los conteos de la comparación", () => {
    const m = renderToStaticMarkup(
      <PresentacionHistorial
        lista={DOS}
        comparacion={{ nuevos: [{}], resueltos: [], persistentes: [{}, {}] }}
      />
    );
    expect(m).toContain("Nuevos: 1");
    expect(m).toContain("Resueltos: 0");
    expect(m).toContain("Persistentes: 2");
  });
});
