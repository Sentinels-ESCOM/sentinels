import { describe, expect, it } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  estadoDesdeError,
  etiquetaTipo,
  fechaCorta,
  resumenConteo,
  type ElementoContexto,
} from "@/lib/reglas-negocio";

const elemento = (id: string, tipo: ElementoContexto["tipo"]): ElementoContexto => ({
  id,
  tipo,
  texto: "texto",
  frase_origen: "frase",
});

// SP6-A21: el subtítulo del diseño dice «4 reglas y 1 requerimiento».
describe("resumenConteo", () => {
  it("cuenta como en el diseño", () => {
    const lista = [
      elemento("R1", "regla_negocio"),
      elemento("R2", "regla_negocio"),
      elemento("R3", "regla_negocio"),
      elemento("R4", "regla_negocio"),
      elemento("Q1", "requerimiento"),
    ];
    expect(resumenConteo(lista)).toBe("4 reglas y 1 requerimiento");
  });

  it("singular y sin los tipos en cero", () => {
    expect(resumenConteo([elemento("R1", "regla_negocio")])).toBe("1 regla");
  });

  it("tres tipos con coma e «y»", () => {
    const lista = [
      elemento("R1", "regla_negocio"),
      elemento("Q1", "requerimiento"),
      elemento("Q2", "requerimiento"),
      elemento("C1", "caso_de_uso"),
    ];
    expect(resumenConteo(lista)).toBe("1 regla, 2 requerimientos y 1 caso de uso");
  });

  it("lista vacía da texto vacío", () => {
    expect(resumenConteo([])).toBe("");
  });
});

describe("etiquetaTipo", () => {
  it("usa las etiquetas del diseño", () => {
    expect(etiquetaTipo("regla_negocio")).toBe("Regla de negocio");
    expect(etiquetaTipo("requerimiento")).toBe("Requerimiento");
    expect(etiquetaTipo("caso_de_uso")).toBe("Caso de uso");
  });
});

describe("fechaCorta", () => {
  it("sin fecha devuelve null", () => {
    expect(fechaCorta(null)).toBeNull();
    expect(fechaCorta("no es fecha")).toBeNull();
  });

  it("incluye el año", () => {
    expect(fechaCorta("2026-10-26T18:00:00+00:00")).toContain("2026");
  });
});

describe("estadoDesdeError", () => {
  it("un 404 es un proyecto ajeno o inexistente", () => {
    expect(estadoDesdeError(new ErrorApi("Proyecto no encontrado.", 404))).toEqual({ tipo: "ajeno" });
  });

  it("la API apagada conserva su mensaje", () => {
    expect(estadoDesdeError(new ErrorApi("No se pudo conectar con la API.", null))).toEqual({
      tipo: "error",
      mensaje: "No se pudo conectar con la API.",
    });
  });
});
