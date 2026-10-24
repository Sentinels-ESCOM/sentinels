import { describe, expect, it } from "vitest";
import { ErrorApi } from "@/lib/api";
import { estadoDesdeError, leerParametrosRegreso, rutaRetorno } from "@/lib/github";

// SP5-A11.2: sin conexión, permiso retirado o API apagada → mensaje en español, nunca la lista vieja.
describe("estadoDesdeError", () => {
  it("un 401 pide conectar GitHub con el mensaje de la API", () => {
    expect(estadoDesdeError(new ErrorApi("Conecta GitHub de nuevo.", 401))).toEqual({
      tipo: "sin-conexion",
      mensaje: "Conecta GitHub de nuevo.",
    });
  });

  it("un 404 de la ruta dice que el servidor todavía no la tiene", () => {
    expect(estadoDesdeError(new ErrorApi("Not Found", 404))).toEqual({
      tipo: "no-disponible",
      mensaje:
        "La conexión con GitHub todavía no está disponible en el servidor. Mientras tanto usa la URL pública.",
    });
  });

  it("la API apagada es un error, no una lista vacía", () => {
    expect(estadoDesdeError(new ErrorApi("No se pudo conectar con la API.", null))).toEqual({
      tipo: "error",
      mensaje: "No se pudo conectar con la API.",
    });
  });

  it("GitHub caído (503) conserva el mensaje del servidor", () => {
    expect(estadoDesdeError(new ErrorApi("El servicio externo no respondió.", 503))).toEqual({
      tipo: "error",
      mensaje: "El servicio externo no respondió.",
    });
  });
});

describe("leerParametrosRegreso", () => {
  it("lee code, installation_id y state", () => {
    const p = new URLSearchParams("code=abc&installation_id=123&setup_action=install&state=xyz");
    expect(leerParametrosRegreso(p)).toEqual({ code: "abc", installation_id: "123", state: "xyz" });
  });

  it("sin code (instalación cancelada) devuelve null", () => {
    expect(leerParametrosRegreso(new URLSearchParams("installation_id=123&state=xyz"))).toBeNull();
  });

  it("un installation_id que no es número devuelve null", () => {
    expect(leerParametrosRegreso(new URLSearchParams("code=a&installation_id=12x&state=s"))).toBeNull();
  });
});

describe("rutaRetorno", () => {
  it("vuelve al proyecto guardado", () => {
    expect(rutaRetorno("/proyectos/0b9e-41aa")).toBe("/proyectos/0b9e-41aa");
  });

  it("no acepta direcciones externas", () => {
    expect(rutaRetorno("https://ejemplo.com/proyectos/1")).toBe("/proyectos");
    expect(rutaRetorno("//ejemplo.com")).toBe("/proyectos");
  });

  it("sin nada guardado va a la lista", () => {
    expect(rutaRetorno(null)).toBe("/proyectos");
  });
});
