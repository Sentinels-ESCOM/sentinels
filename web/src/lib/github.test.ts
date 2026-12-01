import { describe, expect, it } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  estadoDesdeError,
  leerLlegadaDeGithub,
  leerParametrosRegreso,
  leerRegreso,
  MENSAJE_GITHUB_CONECTADO,
  rutaRetorno,
  rutaTrasGithub,
} from "@/lib/github";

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

// S042-P3 (CU-03): el regreso de GitHub. Los destinos están escritos a mano.
describe("leerRegreso", () => {
  it("con code, installation_id y state hay que conectar", () => {
    const p = new URLSearchParams("code=abc&installation_id=123&setup_action=install&state=xyz");
    expect(leerRegreso(p)).toEqual({
      tipo: "conectar",
      parametros: { code: "abc", installation_id: "123", state: "xyz" },
    });
  });

  it("installation_id sin code (la app ya estaba instalada) no es un error", () => {
    const p = new URLSearchParams("installation_id=123&setup_action=update");
    expect(leerRegreso(p)).toEqual({ tipo: "ya-instalada" });
  });

  it("sin nada, o con un installation_id que no es número, está incompleto", () => {
    expect(leerRegreso(new URLSearchParams(""))).toEqual({ tipo: "incompleto" });
    expect(leerRegreso(new URLSearchParams("installation_id=12x"))).toEqual({ tipo: "incompleto" });
    expect(leerRegreso(new URLSearchParams("code=a&installation_id=12x&state=s"))).toEqual({
      tipo: "incompleto",
    });
  });
});

describe("rutaTrasGithub", () => {
  it("recién conectado vuelve al proyecto pidiendo la pestaña GitHub y el aviso", () => {
    expect(rutaTrasGithub("/proyectos/0b9e-41aa", true)).toBe(
      "/proyectos/0b9e-41aa?origen=github&github=conectado",
    );
  });

  it("con la app ya instalada vuelve a la pestaña GitHub sin el aviso", () => {
    expect(rutaTrasGithub("/proyectos/0b9e-41aa", false)).toBe("/proyectos/0b9e-41aa?origen=github");
  });

  it("sin proyecto guardado o con una dirección externa va a la lista, sin parámetros", () => {
    expect(rutaTrasGithub(null, true)).toBe("/proyectos");
    expect(rutaTrasGithub("https://ejemplo.com/proyectos/1", true)).toBe("/proyectos");
  });
});

describe("leerLlegadaDeGithub", () => {
  it("origen=github abre la pestaña; github=conectado además avisa", () => {
    expect(leerLlegadaDeGithub("?origen=github&github=conectado")).toEqual({
      abrirGithub: true,
      conectado: true,
    });
    expect(leerLlegadaDeGithub("?origen=github")).toEqual({ abrirGithub: true, conectado: false });
  });

  it("sin la señal la página abre como siempre (pestaña ZIP, sin aviso)", () => {
    expect(leerLlegadaDeGithub("")).toEqual({ abrirGithub: false, conectado: false });
    expect(leerLlegadaDeGithub("?github=conectado")).toEqual({ abrirGithub: false, conectado: false });
  });

  it("el aviso dice «GitHub conectado»", () => {
    expect(MENSAJE_GITHUB_CONECTADO).toBe(
      "GitHub conectado. Elige un repositorio de la lista para cargarlo.",
    );
  });
});
