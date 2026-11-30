import { describe, expect, it, beforeEach, afterEach } from "vitest";
import { ErrorApi, leerRespuesta, prepararCabeceras } from "@/lib/api";

function crearStorageMock(): Storage {
  let store: Record<string, string> = {};
  return {
    getItem: (key: string) => store[key] ?? null,
    setItem: (key: string, value: string) => {
      store[key] = String(value);
    },
    removeItem: (key: string) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
    key: (index: number) => Object.keys(store)[index] ?? null,
    get length() {
      return Object.keys(store).length;
    },
  };
}

// S016: crear proyecto daba 422 «Datos no válidos: cuerpo» porque el JSON viajaba sin su tipo.
describe("prepararCabeceras", () => {
  const originalStorage = (globalThis as unknown as { localStorage?: Storage }).localStorage;
  let mockStorage: Storage;

  beforeEach(() => {
    mockStorage = crearStorageMock();
    Object.defineProperty(globalThis, "localStorage", {
      value: mockStorage,
      writable: true,
      configurable: true,
    });
  });

  afterEach(() => {
    Object.defineProperty(globalThis, "localStorage", {
      value: originalStorage,
      writable: true,
      configurable: true,
    });
  });

  it("manda como JSON un cuerpo de texto", () => {
    const h = prepararCabeceras({ method: "POST", body: JSON.stringify({ nombre: "x" }) }, "t");
    expect(h.get("Content-Type")).toBe("application/json");
    expect(h.get("Authorization")).toBe("Bearer t");
  });

  it("no toca un FormData (el zip lleva su propio tipo)", () => {
    const h = prepararCabeceras({ method: "POST", body: new FormData() }, "t");
    expect(h.get("Content-Type")).toBeNull();
  });

  it("respeta un tipo que ya venía", () => {
    const h = prepararCabeceras(
      { body: "x", headers: { "Content-Type": "text/plain" } },
      "t",
    );
    expect(h.get("Content-Type")).toBe("text/plain");
  });

  it("agrega X-Modelo-Preferido si está configurado en localStorage", () => {
    mockStorage.setItem("sentinels-modelo-ia", "claude");
    const h = prepararCabeceras({ method: "GET" }, "t");
    expect(h.get("X-Modelo-Preferido")).toBe("claude");
  });

  it("respeta X-Modelo-Preferido si ya venía en init.headers", () => {
    mockStorage.setItem("sentinels-modelo-ia", "claude");
    const h = prepararCabeceras(
      { method: "GET", headers: { "X-Modelo-Preferido": "gemini" } },
      "t",
    );
    expect(h.get("X-Modelo-Preferido")).toBe("gemini");
  });
});

describe("leerRespuesta", () => {
  it("devuelve el JSON de una respuesta correcta", async () => {
    const r = new Response(JSON.stringify({ proyectos: [] }), { status: 200 });
    expect(await leerRespuesta(r)).toEqual({ proyectos: [] });
  });

  it("204 devuelve null", async () => {
    expect(await leerRespuesta(new Response(null, { status: 204 }))).toBeNull();
  });

  it("un error lanza ErrorApi con el detail del servidor", async () => {
    const r = new Response(JSON.stringify({ detail: "Proyecto no encontrado." }), { status: 404 });
    await expect(leerRespuesta(r)).rejects.toEqual(
      new ErrorApi("Proyecto no encontrado.", 404, { detail: "Proyecto no encontrado." }),
    );
  });

  // S036-P6: desde el contrato v0.8 la API responde {codigo, mensaje} (api/app/errores.py).
  it("un error v0.8 {codigo, mensaje} lanza ErrorApi con el mensaje", async () => {
    const cuerpo = { codigo: "no_encontrado", mensaje: "Este proyecto todavía no se ha analizado." };
    const r = new Response(JSON.stringify(cuerpo), { status: 404 });
    await expect(leerRespuesta(r)).rejects.toEqual(
      new ErrorApi("Este proyecto todavía no se ha analizado.", 404, cuerpo),
    );
  });

  it("preserva el mensaje de rechazo de contexto por caracteres no permitidos", async () => {
    const mensaje = "El contexto contiene caracteres no permitidos.";
    const cuerpo = { codigo: "entrada_invalida", mensaje };
    const r = new Response(JSON.stringify(cuerpo), { status: 422 });
    await expect(leerRespuesta(r)).rejects.toEqual(new ErrorApi(mensaje, 422, cuerpo));
  });

  it("un mensaje vacío no gana: cae al detail y luego al estado", async () => {
    const r = new Response(JSON.stringify({ mensaje: "  ", detail: "Del formato viejo." }), {
      status: 400,
    });
    await expect(leerRespuesta(r)).rejects.toThrow("Del formato viejo.");
    const s = new Response(JSON.stringify({ codigo: "x", mensaje: "" }), { status: 409 });
    await expect(leerRespuesta(s)).rejects.toThrow("La API respondió con el estado 409.");
  });

  it("un 422 con motivo lo muestra", async () => {
    const r = new Response(JSON.stringify({ detail: { motivo: "El zip trae rutas peligrosas." } }), {
      status: 422,
    });
    await expect(leerRespuesta(r)).rejects.toThrow("El zip trae rutas peligrosas.");
  });

  it("un error sin cuerpo dice el estado, no inventa datos", async () => {
    await expect(leerRespuesta(new Response("x", { status: 503 }))).rejects.toThrow(
      "La API respondió con el estado 503.",
    );
  });
});
