import { describe, expect, it } from "vitest";
import { razonSinRecomendada } from "@/lib/sin-recomendada";

// SP8-A17.1 (AC-S7-03). Los textos esperados se escriben a mano, no se derivan de las constantes.

type Estado = "conserva" | "rompe" | "no se pudo validar";

function alt(estado: Estado, { cumple = true, recomendada = false } = {}) {
  return {
    recomendada,
    veredicto: { cumple },
    validacion: { estado, pasan_original: 0, pasan_corregido: 0, total: 0, rotas: [], motivo: null },
  };
}

describe("razonSinRecomendada", () => {
  it("no dice nada si alguna es recomendada", () => {
    expect(razonSinRecomendada([alt("conserva", { recomendada: true }), alt("rompe")])).toBeNull();
  });

  it("no dice nada sin alternativas", () => {
    expect(razonSinRecomendada([])).toBeNull();
  });

  it("no inventa razón si la API se contradice (cumple y conserva sin recomendada)", () => {
    expect(razonSinRecomendada([alt("conserva")])).toBeNull();
  });

  it("dos que rompen: el texto del diseño", () => {
    expect(razonSinRecomendada([alt("rompe"), alt("rompe")])).toEqual({
      titulo: "Ninguna alternativa conserva el comportamiento",
      texto: "Las 2 alternativas rompen al menos una prueba. Revisa los cambios con cuidado o corrige el hallazgo a mano.",
    });
  });

  it("una sola que rompe: en singular", () => {
    expect(razonSinRecomendada([alt("rompe")])).toEqual({
      titulo: "Ninguna alternativa conserva el comportamiento",
      texto: "La alternativa rompe al menos una prueba. Revisa los cambios con cuidado o corrige el hallazgo a mano.",
    });
  });

  it("AC-S7-03 en Vercel: todas sin validar no dice que rompen (N3) pero dice por qué", () => {
    const razon = razonSinRecomendada([alt("no se pudo validar"), alt("no se pudo validar")]);
    expect(razon).toEqual({
      titulo: "Ninguna alternativa se puede recomendar",
      texto:
        "La recomendada debe cumplir las tres revisiones y conservar el comportamiento con pruebas ejecutadas; " +
        "ninguna de las 2 se pudo validar. Revisa los cambios con cuidado o corrige el hallazgo a mano.",
    });
    expect(razon?.texto).not.toContain("rompe");
  });

  it("una sola sin validar", () => {
    expect(razonSinRecomendada([alt("no se pudo validar")])?.texto).toBe(
      "La recomendada debe cumplir las tres revisiones y conservar el comportamiento con pruebas ejecutadas; " +
        "esta no se pudo validar. Revisa los cambios con cuidado o corrige el hallazgo a mano.",
    );
  });

  it("mezcla: cuenta cada motivo", () => {
    expect(
      razonSinRecomendada([alt("rompe"), alt("no se pudo validar"), alt("conserva", { cumple: false })])?.texto,
    ).toBe(
      "La recomendada debe cumplir las tres revisiones y conservar el comportamiento con pruebas ejecutadas; " +
        "1 rompe al menos una prueba, 1 no se pudo validar y 1 no cumple la revisión sin ejecutar. " +
        "Revisa los cambios con cuidado o corrige el hallazgo a mano.",
    );
  });

  it("dos sin validar y una que rompe: plurales", () => {
    expect(
      razonSinRecomendada([alt("no se pudo validar"), alt("no se pudo validar"), alt("rompe")])?.texto,
    ).toContain("1 rompe al menos una prueba y 2 no se pudieron validar.");
  });
});
