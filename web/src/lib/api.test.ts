import { describe, expect, it } from "vitest";
import { ErrorApi, leerRespuesta, prepararCabeceras } from "@/lib/api";

// S016: crear proyecto daba 422 «Datos no válidos: cuerpo» porque el JSON viajaba sin su tipo.
describe("prepararCabeceras", () => {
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
    await expect(leerRespuesta(r)).rejects.toEqual(new ErrorApi("Proyecto no encontrado.", 404));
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
