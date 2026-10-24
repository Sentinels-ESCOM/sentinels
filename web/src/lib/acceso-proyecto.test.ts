import { describe, expect, it } from "vitest";
import { ErrorApi } from "@/lib/api";
import { accesoDesdeError } from "@/lib/acceso-proyecto";

// SP5-A17.2: el proyecto de otra cuenta llega como 404 y no debe mostrar controles (H6).
describe("accesoDesdeError", () => {
  it("un 404 es «no existe o no es tuyo»", () => {
    expect(accesoDesdeError(new ErrorApi("Proyecto no encontrado.", 404))).toEqual({ tipo: "ajeno" });
  });

  it("la API apagada no se confunde con un proyecto ajeno", () => {
    expect(accesoDesdeError(new ErrorApi("No se pudo conectar con la API.", null))).toEqual({
      tipo: "error",
      mensaje: "No se pudo conectar con la API.",
    });
  });

  it("un 503 conserva el mensaje del servidor", () => {
    expect(accesoDesdeError(new ErrorApi("El servicio externo no respondió.", 503))).toEqual({
      tipo: "error",
      mensaje: "El servicio externo no respondió.",
    });
  });

  it("algo que no es un Error da un mensaje en español", () => {
    expect(accesoDesdeError("x")).toEqual({
      tipo: "error",
      mensaje: "No se pudo comprobar el proyecto.",
    });
  });
});
