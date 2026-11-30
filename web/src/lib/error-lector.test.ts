import { describe, it, expect } from "vitest";
import { extraerMensajeError } from "./error-lector";

describe("error-lector (SP10-A17.1, PA-036.4)", () => {
  it("extrae el mensaje del formato {codigo, mensaje} de la API", () => {
    const payload = {
      codigo: "sin_cuota",
      mensaje: "Has agotado las 20 consultas diarias de IA.",
    };
    expect(extraerMensajeError(payload)).toBe(
      "Has agotado las 20 consultas diarias de IA."
    );
  });

  it("prioriza mensaje sobre detail si ambos están presentes", () => {
    const payload = {
      codigo: "entrada_invalida",
      mensaje: "El texto no contiene reglas ni casos de uso.",
      detail: "Validation error in request body",
    };
    expect(extraerMensajeError(payload)).toBe(
      "El texto no contiene reglas ni casos de uso."
    );
  });

  it("usa detail como respaldo si mensaje no está presente", () => {
    const payload = {
      detail: "No se encontró el proyecto especificado.",
    };
    expect(extraerMensajeError(payload)).toBe(
      "No se encontró el proyecto especificado."
    );
  });

  it("extrae mensaje anidado dentro de detail", () => {
    const payload = {
      detail: {
        codigo: "error_proveedor",
        mensaje: "El proveedor externo de IA no respondió a tiempo.",
      },
    };
    expect(extraerMensajeError(payload)).toBe(
      "El proveedor externo de IA no respondió a tiempo."
    );
  });

  it("usa el mensaje de fallback si el payload está vacío o no es un objeto", () => {
    expect(extraerMensajeError({}, "Fallback de prueba")).toBe("Fallback de prueba");
    expect(extraerMensajeError(null, "Fallback nulo")).toBe("Fallback nulo");
    expect(extraerMensajeError(undefined, "Fallback indefinido")).toBe(
      "Fallback indefinido"
    );
    expect(extraerMensajeError("error en string", "Fallback genérico")).toBe(
      "Fallback genérico"
    );
  });

  it("maneja errores de tipo Error y errores de red", () => {
    expect(extraerMensajeError(new Error("Error personalizado"))).toBe(
      "Error personalizado"
    );
    expect(extraerMensajeError(new TypeError("Failed to fetch"))).toBe(
      "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo."
    );
  });
});
