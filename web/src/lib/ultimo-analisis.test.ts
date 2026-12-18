import { describe, expect, it, vi } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  cargarUltimosAnalisis,
  resolverUltimosDeLista,
  type PedirApi,
  type UltimoAnalisis,
} from "@/lib/ultimo-analisis";

// S043-P2: las tarjetas de /proyectos nunca se quedan en «Consultando…». La API se simula; los
// esperados (qué se pide, cuántas veces, qué estado final) están escritos a mano.

const CONTEO = { "crítica": 0, alta: 1, media: 2, baja: 3 };

function inicioCon(
  proyectos: { id: string; total: number | null }[],
): unknown {
  return {
    total_proyectos: proyectos.length,
    ultimo_analisis_en: null,
    hallazgos: CONTEO,
    proyectos: proyectos.map((p) => ({
      id: p.id,
      nombre: `Proyecto ${p.id}`,
      origen: null,
      ultimo_analisis:
        p.total === null
          ? null
          : { id: `a-${p.id}`, creado_en: "2026-12-02T18:00:00Z", total: p.total, por_severidad: CONTEO },
    })),
    actividad: [],
  };
}

async function correr(ids: string[], pedir: PedirApi, opciones = {}) {
  const resultado: Record<string, UltimoAnalisis> = {};
  await cargarUltimosAnalisis(ids, pedir, (id, u) => (resultado[id] = u), opciones);
  return resultado;
}

describe("cargarUltimosAnalisis", () => {
  it("con 3 proyectos que /inicio trae, hace UNA sola petición y resuelve a todos", async () => {
    const rutas: string[] = [];
    const pedir: PedirApi = async (ruta) => {
      rutas.push(ruta);
      return inicioCon([{ id: "a", total: 16 }, { id: "b", total: null }, { id: "c", total: 1 }]);
    };

    const r = await correr(["a", "b", "c"], pedir);

    expect(rutas).toEqual(["/inicio"]);
    expect(r).toEqual({
      a: { estado: "con-analisis", total: 16, creadoEn: "2026-12-02T18:00:00Z" },
      b: { estado: "sin-analisis" },
      c: { estado: "con-analisis", total: 1, creadoEn: "2026-12-02T18:00:00Z" },
    });
  });

  it("los que /inicio no trae se piden uno por uno y 404 es «sin análisis»", async () => {
    const rutas: string[] = [];
    const pedir: PedirApi = async (ruta) => {
      rutas.push(ruta);
      if (ruta === "/inicio") return inicioCon([{ id: "a", total: 5 }]);
      if (ruta === "/proyectos/b/analisis/ultimo") return { total: 7, creado_en: "2026-12-01T10:00:00Z" };
      throw new ErrorApi("No hay análisis", 404);
    };

    const r = await correr(["a", "b", "c"], pedir);

    expect(rutas.sort()).toEqual(["/inicio", "/proyectos/b/analisis/ultimo", "/proyectos/c/analisis/ultimo"]);
    expect(r.a).toMatchObject({ estado: "con-analisis", total: 5 });
    expect(r.b).toEqual({ estado: "con-analisis", total: 7, creadoEn: "2026-12-01T10:00:00Z" });
    expect(r.c).toEqual({ estado: "sin-analisis" });
  });

  it("si /inicio falla igual se resuelven todos, y un error es «error», nunca «cargando»", async () => {
    const pedir: PedirApi = async (ruta) => {
      if (ruta === "/inicio") throw new ErrorApi("sin servicio", 503);
      if (ruta.includes("/b/")) throw new ErrorApi("sin servicio", 503);
      return { total: 2, creado_en: "2026-12-01T10:00:00Z" };
    };

    const r = await correr(["a", "b"], pedir);

    expect(r.a).toMatchObject({ estado: "con-analisis", total: 2 });
    expect(r.b).toEqual({ estado: "error" });
  });

  it("una petición que no contesta se rinde a su tope y queda en «error»", async () => {
    const pedir: PedirApi = (ruta, signal) =>
      new Promise((_, rechazar) => {
        signal.addEventListener("abort", () => rechazar(new Error("abortada")));
        void ruta;
      });

    const r = await correr(["a", "b"], pedir, { maximoMs: 20 });

    expect(r).toEqual({ a: { estado: "error" }, b: { estado: "error" } });
  });

  it("una respuesta que no es un análisis queda en «error»", async () => {
    const pedir: PedirApi = async (ruta) => (ruta === "/inicio" ? {} : { total: "muchos" });

    const r = await correr(["a"], pedir);

    expect(r).toEqual({ a: { estado: "error" } });
  });

  it("nunca hay más de 3 peticiones a la vez y 32 proyectos terminan todos", async () => {
    let activas = 0;
    let maximo = 0;
    const pedir: PedirApi = async (ruta) => {
      if (ruta === "/inicio") return inicioCon([]);
      activas += 1;
      maximo = Math.max(maximo, activas);
      await new Promise((ok) => setTimeout(ok, 2));
      activas -= 1;
      return { total: 1, creado_en: "2026-12-01T10:00:00Z" };
    };
    const ids = Array.from({ length: 32 }, (_, i) => `p${i}`);

    const r = await correr(ids, pedir);

    expect(maximo).toBe(3);
    expect(Object.keys(r)).toHaveLength(32);
    expect(Object.values(r).every((u) => u.estado === "con-analisis")).toBe(true);
  });

  it("sin proyectos no pide nada", async () => {
    let llamadas = 0;
    await correr([], async () => {
      llamadas += 1;
      return {};
    });
    expect(llamadas).toBe(0);
  });
});

// S043-P5: la lista de proyectos ya trae el último análisis; solo lo que falta se pide aparte.
describe("resolverUltimosDeLista", () => {
  const FECHA = "2026-12-02T18:00:00Z";

  it("con el campo en toda la lista hace CERO peticiones (ni /inicio ni …/analisis/ultimo)", async () => {
    const rutas: string[] = [];
    const pedir: PedirApi = async (ruta) => {
      rutas.push(ruta);
      return {};
    };
    const resultado: Record<string, UltimoAnalisis> = {};

    await resolverUltimosDeLista(
      [
        { id: "a", ultimo_analisis: { total: 16, creado_en: FECHA } },
        { id: "b", ultimo_analisis: null },
        { id: "c", ultimo_analisis: { total: 1, creado_en: FECHA } },
      ],
      pedir,
      (id, u) => (resultado[id] = u),
    );

    expect(rutas).toEqual([]);
    expect(resultado).toEqual({
      a: { estado: "con-analisis", total: 16, creadoEn: FECHA },
      b: { estado: "sin-analisis" },
      c: { estado: "con-analisis", total: 1, creadoEn: FECHA },
    });
  });

  it("32 proyectos con el campo: cero peticiones y los 32 resueltos", async () => {
    const pedir = vi.fn<PedirApi>(async () => ({}));
    const resultado: Record<string, UltimoAnalisis> = {};
    const lista = Array.from({ length: 32 }, (_, i) => ({
      id: `p${i}`,
      ultimo_analisis: i % 4 === 0 ? null : { total: i, creado_en: FECHA },
    }));

    await resolverUltimosDeLista(lista, pedir, (id, u) => (resultado[id] = u));

    expect(pedir).not.toHaveBeenCalled();
    expect(Object.keys(resultado)).toHaveLength(32);
  });

  it("sin el campo (API vieja) sigue el camino de P2: /inicio y luego uno por uno", async () => {
    const rutas: string[] = [];
    const pedir: PedirApi = async (ruta) => {
      rutas.push(ruta);
      if (ruta === "/inicio") return inicioCon([{ id: "a", total: 5 }]);
      return { total: 7, creado_en: FECHA };
    };
    const resultado: Record<string, UltimoAnalisis> = {};

    await resolverUltimosDeLista([{ id: "a" }, { id: "b" }], pedir, (id, u) => (resultado[id] = u));

    expect(rutas.sort()).toEqual(["/inicio", "/proyectos/b/analisis/ultimo"]);
    expect(resultado.a).toMatchObject({ estado: "con-analisis", total: 5 });
    expect(resultado.b).toEqual({ estado: "con-analisis", total: 7, creadoEn: FECHA });
  });

  it("mezcla: los que traen el campo no se piden; solo el que no lo trae", async () => {
    const rutas: string[] = [];
    const pedir: PedirApi = async (ruta) => {
      rutas.push(ruta);
      if (ruta === "/inicio") throw new ErrorApi("sin servicio", 503);
      return { total: 2, creado_en: FECHA };
    };
    const resultado: Record<string, UltimoAnalisis> = {};

    await resolverUltimosDeLista(
      [{ id: "a", ultimo_analisis: null }, { id: "b" }, { id: "c", ultimo_analisis: { total: 9, creado_en: FECHA } }],
      pedir,
      (id, u) => (resultado[id] = u),
    );

    expect(rutas).toContain("/proyectos/b/analisis/ultimo");
    expect(rutas.some((r) => r.includes("/a/") || r.includes("/c/"))).toBe(false);
    expect(resultado.a).toEqual({ estado: "sin-analisis" });
    expect(resultado.c).toMatchObject({ total: 9 });
  });

  it("un campo malformado no se cree: se pide aparte", async () => {
    const pedir = vi.fn<PedirApi>(async (ruta) =>
      ruta === "/inicio" ? inicioCon([]) : { total: 3, creado_en: FECHA },
    );
    const resultado: Record<string, UltimoAnalisis> = {};

    await resolverUltimosDeLista(
      [{ id: "a", ultimo_analisis: { total: "muchos", creado_en: 5 } as unknown as { total: number; creado_en: string } }],
      pedir,
      (id, u) => (resultado[id] = u),
    );

    expect(pedir).toHaveBeenCalledWith("/proyectos/a/analisis/ultimo", expect.anything());
    expect(resultado.a).toMatchObject({ estado: "con-analisis", total: 3 });
  });
});
