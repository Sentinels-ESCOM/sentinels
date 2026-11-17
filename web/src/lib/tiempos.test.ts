import { describe, expect, it } from "vitest";
import { dosAlternativas } from "@/lib/__fixtures__/alternativas";
import { parsearAlternativas } from "@/lib/alternativas";
import { anchosBarras, parsearTiempos, resumenTiempos, textoMs, textoPorcentaje } from "@/lib/tiempos";

// SP8-A15 · RF-20. Esperados escritos a mano con los números del diseño (12.4 / 3.1 / 14.6 ms).

const medido = { estado: "medido", original_ms: 12.4, optimizada_ms: 3.1, mejora_pct: 75, corridas: 15, motivo: null };
const noMedido = {
  estado: "no medido",
  original_ms: null,
  optimizada_ms: null,
  mejora_pct: null,
  corridas: null,
  motivo: "El entorno aislado no está disponible.",
};

describe("parsearTiempos (contrato v0.8)", () => {
  it("acepta «medido» completo", () => {
    expect(parsearTiempos(medido)).toEqual(medido);
  });

  it("acepta «no medido» con motivo y sin cifras", () => {
    expect(parsearTiempos(noMedido)).toEqual({ estado: "no medido", motivo: "El entorno aislado no está disponible." });
  });

  it("sin `tiempos` (hallazgo que no es de optimización o API v0.7) da null", () => {
    expect(parsearTiempos(null)).toBeNull();
    expect(parsearTiempos(undefined)).toBeNull();
  });

  it("descarta mejora sin corridas", () => {
    expect(parsearTiempos({ ...medido, corridas: null })).toBeNull();
    expect(parsearTiempos({ ...medido, corridas: 0 })).toBeNull();
  });

  it("descarta «no medido» con alguna cifra (ni «0 ms»)", () => {
    expect(parsearTiempos({ ...noMedido, original_ms: 0 })).toBeNull();
    expect(parsearTiempos({ ...noMedido, mejora_pct: 0 })).toBeNull();
  });

  it("descarta «no medido» sin motivo", () => {
    expect(parsearTiempos({ ...noMedido, motivo: "  " })).toBeNull();
  });

  it("descarta un estado desconocido o tiempos negativos", () => {
    expect(parsearTiempos({ ...medido, estado: "estimado" })).toBeNull();
    expect(parsearTiempos({ ...medido, original_ms: -1 })).toBeNull();
  });
});

describe("parsearAlternativas con tiempos", () => {
  it("conserva los tiempos de cada alternativa", () => {
    const respuesta = parsearAlternativas({
      ...dosAlternativas,
      alternativas: [{ ...dosAlternativas.alternativas[0], tiempos: medido }, dosAlternativas.alternativas[1]],
    });
    expect(respuesta?.alternativas[0].tiempos).toEqual(medido);
    expect(respuesta?.alternativas[1].tiempos).toBeUndefined();
  });

  it("unos tiempos fuera de contrato no tiran la alternativa: se quedan sin tiempos", () => {
    const respuesta = parsearAlternativas({
      ...dosAlternativas,
      alternativas: [{ ...dosAlternativas.alternativas[0], tiempos: { ...medido, corridas: null } }, dosAlternativas.alternativas[1]],
    });
    expect(respuesta?.alternativas).toHaveLength(2);
    expect(respuesta?.alternativas[0].tiempos).toBeUndefined();
  });
});

describe("textos de la vista", () => {
  it("mejora: «75 % menos tiempo · 3.1 ms contra 12.4 ms»", () => {
    expect(resumenTiempos(medido as never)).toEqual({
      tipo: "mejora",
      titulo: "75 % menos tiempo",
      detalle: "3.1 ms contra 12.4 ms",
      columna: "75 % menos",
    });
  });

  it("más lenta: «No es más rápida: 18 % más lenta»", () => {
    expect(resumenTiempos({ ...medido, optimizada_ms: 14.6, mejora_pct: -17.7 } as never)).toEqual({
      tipo: "mas-lenta",
      titulo: "No es más rápida: 18 % más lenta",
      columna: "18 % más lenta",
    });
  });

  it("no medido: el motivo y ninguna cifra", () => {
    const resumen = resumenTiempos({ estado: "no medido", motivo: "No hay una entrada fija para medir esta función." });
    expect(resumen).toEqual({
      tipo: "no-medido",
      titulo: "No medido",
      motivo: "No hay una entrada fija para medir esta función.",
      columna: "No medido",
    });
    expect(JSON.stringify(resumen)).not.toMatch(/\d/);
  });

  it("formatos de ms y de %", () => {
    expect(textoMs(12.4)).toBe("12.4 ms");
    expect(textoMs(3)).toBe("3.0 ms");
    expect(textoMs(1534.2)).toBe("1,534.2 ms");
    expect(textoPorcentaje(-17.7)).toBe("18 %");
    expect(textoPorcentaje(0.4)).toBe("0.4 %");
  });

  it("barras relativas a la más larga (diseño: 100/25 y 85/100)", () => {
    expect(anchosBarras(medido as never)).toEqual({ original: 100, optimizada: 25 });
    expect(anchosBarras({ ...medido, optimizada_ms: 14.6 } as never)).toEqual({ original: 85, optimizada: 100 });
  });
});
