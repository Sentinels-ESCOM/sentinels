import { describe, expect, it } from "vitest";
import type { ValidacionAlternativa } from "@/lib/alternativas";
import {
  contenidoPruebas,
  listaPruebas,
  nombresDePruebas,
  textoMotivo,
  tituloResultado,
} from "@/lib/por-que-funciona";

// SP7-A17: esperados escritos a mano.

const conserva: ValidacionAlternativa = {
  estado: "conserva",
  pasan_original: 2,
  pasan_corregido: 2,
  total: 2,
  rotas: [],
  motivo: null,
};

const archivo = [
  "import pytest",
  "",
  "def test_uno():",
  "    assert True",
  "",
  "class TestGrupo:",
  "    async def test_dos(self):",
  "        assert True",
  "",
  "def ayudante_test():",
  "    pass",
].join("\n");

describe("tituloResultado", () => {
  it("usa los textos del diseño, en singular y en plural", () => {
    expect(tituloResultado(conserva)).toBe("Conserva el comportamiento");
    expect(tituloResultado({ ...conserva, estado: "rompe", pasan_corregido: 1, rotas: ["test_uno"] })).toBe(
      "Rompe 1 prueba",
    );
    expect(tituloResultado({ ...conserva, estado: "rompe", pasan_corregido: 0, rotas: ["a", "b"] })).toBe(
      "Rompe 2 pruebas",
    );
    expect(tituloResultado({ ...conserva, estado: "no se pudo validar" })).toBe("No se pudo validar");
  });

  it("si «rompe» llega sin nombres, cuenta las que dejaron de pasar", () => {
    expect(
      tituloResultado({ ...conserva, estado: "rompe", pasan_original: 4, pasan_corregido: 1, total: 4 }),
    ).toBe("Rompe 3 pruebas");
  });
});

describe("textoMotivo", () => {
  it("el entorno apagado se dice como en el diseño (A17.3)", () => {
    expect(textoMotivo("entorno aislado apagado")).toBe("El entorno aislado no está disponible en el servidor.");
    expect(textoMotivo(" Entorno aislado apagado ")).toBe("El entorno aislado no está disponible en el servidor.");
  });

  it("otro motivo va tal cual, con mayúscula y punto", () => {
    expect(textoMotivo("el diff no aplica sobre el archivo original")).toBe(
      "El diff no aplica sobre el archivo original.",
    );
  });

  it("sin motivo lo dice", () => {
    expect(textoMotivo(null)).toBe("La API no dijo la razón.");
    expect(textoMotivo("  ")).toBe("La API no dijo la razón.");
  });
});

describe("archivo de pruebas", () => {
  it("un nombre no es contenido; un texto con saltos de línea sí", () => {
    expect(contenidoPruebas({ origen: "proyecto", archivo: "tests/test_db.py" })).toBeNull();
    expect(contenidoPruebas({ origen: "ia", archivo: null })).toBeNull();
    expect(contenidoPruebas(null)).toBeNull();
    expect(contenidoPruebas({ origen: "ia", archivo })).toBe(archivo);
  });

  it("saca los nombres test_… sin ejecutar nada, incluidos métodos y async", () => {
    expect(nombresDePruebas(archivo)).toEqual(["test_uno", "test_dos"]);
  });
});

describe("listaPruebas", () => {
  const pruebas = { origen: "ia" as const, archivo };

  it("marca cada prueba cuando el archivo trae las mismas que cuenta la API", () => {
    expect(listaPruebas(conserva, pruebas)).toEqual([
      { nombre: "test_uno", resultado: "pasa" },
      { nombre: "test_dos", resultado: "pasa" },
    ]);
    expect(
      listaPruebas({ ...conserva, estado: "rompe", pasan_corregido: 1, rotas: ["test_dos"] }, pruebas),
    ).toEqual([
      { nombre: "test_uno", resultado: "pasa" },
      { nombre: "test_dos", resultado: "rota" },
    ]);
  });

  it("si hubo descartadas (el archivo trae más), solo lista las rotas", () => {
    const rompe: ValidacionAlternativa = {
      estado: "rompe",
      pasan_original: 1,
      pasan_corregido: 0,
      total: 1,
      rotas: ["test_uno"],
      motivo: null,
    };
    expect(listaPruebas(rompe, pruebas)).toEqual([{ nombre: "test_uno", resultado: "rota" }]);
    expect(listaPruebas({ ...conserva, total: 1, pasan_original: 1, pasan_corregido: 1 }, pruebas)).toEqual([]);
  });

  it("sin el contenido del archivo, solo las rotas que nombra la API", () => {
    expect(
      listaPruebas(
        { ...conserva, estado: "rompe", pasan_corregido: 1, rotas: ["test_x"] },
        { origen: "proyecto", archivo: "tests/test_db.py" },
      ),
    ).toEqual([{ nombre: "test_x", resultado: "rota" }]);
  });

  it("con «no se pudo validar» no lista nada", () => {
    expect(listaPruebas({ ...conserva, estado: "no se pudo validar", motivo: "entorno aislado apagado" }, pruebas)).toEqual([]);
  });
});
