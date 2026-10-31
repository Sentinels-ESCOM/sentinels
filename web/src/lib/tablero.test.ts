import { describe, expect, it } from "vitest";
import type { Hallazgo } from "@/lib/tipos-hallazgo";
import {
  contarPorSeveridad,
  fechaAnalisis,
  filtrarHallazgos,
  ordenarPorSeveridad,
  paginar,
  partirRuta,
} from "@/lib/tablero";
import { contarPorTipo } from "@/lib/tipos-problema";

// SP6-A15.3: los conteos por severidad y por tipo coinciden con la lista y el filtro sigue
// funcionando. Los esperados están escritos a mano a partir de esta lista de 7 hallazgos.
type H = Pick<Hallazgo, "id" | "severidad" | "rf" | "eje">;
const LISTA: H[] = [
  { id: "1", severidad: "baja", rf: "RF-09" },
  { id: "2", severidad: "crítica", rf: "RF-13" },
  { id: "3", severidad: "media", rf: "RF-08" },
  { id: "4", severidad: "alta", rf: "RF-14" },
  { id: "5", severidad: "baja", rf: "RF-07" },
  { id: "6", severidad: "alta", rf: "RF-15" },
  { id: "7", severidad: "baja", rf: "RF-13", eje: "buenas prácticas" },
];

const ids = (l: H[]) => l.map((h) => h.id);

describe("contarPorSeveridad", () => {
  it("cuenta cada severidad de la lista", () => {
    expect(contarPorSeveridad(LISTA)).toEqual({ critica: 1, alta: 2, media: 1, baja: 3 });
  });

  it("da ceros con la lista vacía", () => {
    expect(contarPorSeveridad([])).toEqual({ critica: 0, alta: 0, media: 0, baja: 0 });
  });
});

describe("filtrarHallazgos", () => {
  it("sin filtros deja pasar todo", () => {
    expect(ids(filtrarHallazgos(LISTA, [], null))).toEqual(["1", "2", "3", "4", "5", "6", "7"]);
  });

  it("filtra por varias severidades a la vez", () => {
    expect(ids(filtrarHallazgos(LISTA, ["critica", "alta"], null))).toEqual(["2", "4", "6"]);
  });

  it("filtra por tipo; el eje de la API manda sobre el RF", () => {
    expect(ids(filtrarHallazgos(LISTA, [], "seguridad"))).toEqual(["2", "4", "6"]);
    expect(ids(filtrarHallazgos(LISTA, [], "buenas-practicas"))).toEqual(["1", "3", "5", "7"]);
  });

  it("combina severidad y tipo", () => {
    expect(ids(filtrarHallazgos(LISTA, ["baja"], "buenas-practicas"))).toEqual(["1", "5", "7"]);
    expect(ids(filtrarHallazgos(LISTA, ["media"], "seguridad"))).toEqual([]);
  });

  it("los renglones de cada botón son iguales a su conteo (RF-25)", () => {
    const sev = contarPorSeveridad(LISTA);
    expect(filtrarHallazgos(LISTA, ["critica"], null)).toHaveLength(sev.critica);
    expect(filtrarHallazgos(LISTA, ["alta"], null)).toHaveLength(sev.alta);
    expect(filtrarHallazgos(LISTA, ["media"], null)).toHaveLength(sev.media);
    expect(filtrarHallazgos(LISTA, ["baja"], null)).toHaveLength(sev.baja);
    for (const c of contarPorTipo(LISTA)) {
      expect(filtrarHallazgos(LISTA, [], c.tipo)).toHaveLength(c.total);
    }
  });
});

describe("ordenarPorSeveridad", () => {
  it("pone crítica primero y conserva el orden de la API dentro de cada severidad", () => {
    expect(ids(ordenarPorSeveridad(LISTA))).toEqual(["2", "4", "6", "3", "1", "5", "7"]);
  });

  it("no cambia la lista original", () => {
    ordenarPorSeveridad(LISTA);
    expect(LISTA[0].id).toBe("1");
  });
});

describe("paginar", () => {
  const ochentaYNueve = Array.from({ length: 89 }, (_, i) => i + 1);

  it("primera página: 1–25 de 89", () => {
    const p = paginar(ochentaYNueve, 0);
    expect([p.desde, p.hasta, p.total, p.paginas, p.items.length]).toEqual([1, 25, 89, 4, 25]);
  });

  it("última página: 76–89 de 89", () => {
    const p = paginar(ochentaYNueve, 3);
    expect([p.numero, p.desde, p.hasta, p.items.length]).toEqual([3, 76, 89, 14]);
    expect(p.items[0]).toBe(76);
  });

  it("una página que ya no existe se queda en la última", () => {
    expect(paginar(ochentaYNueve, 9).numero).toBe(3);
    expect(paginar([1, 2, 3], 2).numero).toBe(0);
  });

  it("lista vacía: 0–0 de 0 y una sola página", () => {
    const p = paginar([], 0);
    expect([p.desde, p.hasta, p.total, p.paginas]).toEqual([0, 0, 0, 1]);
  });
});

describe("partirRuta", () => {
  it("separa la carpeta del nombre", () => {
    expect(partirRuta("AI103-Code-Samples/agents/planner.py")).toEqual({
      dir: "AI103-Code-Samples/agents/",
      base: "planner.py",
    });
  });

  it("un archivo en la raíz no tiene carpeta", () => {
    expect(partirRuta("main.py")).toEqual({ dir: "", base: "main.py" });
  });
});

describe("fechaAnalisis", () => {
  it("escribe la fecha como en el diseño", () => {
    expect(fechaAnalisis("2026-10-26T20:00:00Z", "UTC")).toBe("26 oct 2026, 20:00");
    expect(fechaAnalisis("2026-03-05T07:09:00Z", "UTC")).toBe("5 mar 2026, 07:09");
  });

  it("una fecha inválida no se muestra", () => {
    expect(fechaAnalisis("no-es-fecha")).toBe("");
  });
});
