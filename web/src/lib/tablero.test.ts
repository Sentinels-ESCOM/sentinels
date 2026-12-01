import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { FiltrosTablero } from "@/components/sentinels/filtros-tablero";
import type { Hallazgo } from "@/lib/tipos-hallazgo";
import {
  buscarHallazgos,
  consultaConEstadoTablero,
  contarPorSeveridad,
  fechaAnalisis,
  filtrarHallazgos,
  filtrarPorFiltrosTablero,
  leerEstadoTablero,
  limpiarFiltrosYBusqueda,
  ordenarHallazgos,
  ordenarPorSeveridad,
  paginar,
  partirRuta,
  FILTROS_TABLERO_VACIOS,
  type EstadoTablero,
  type FiltrosTablero as EstadoFiltrosTablero,
} from "@/lib/tablero";
import { admiteAlternativas, contarPorTipo, nombreRf, tipoDe } from "@/lib/tipos-problema";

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

// SP7-A18.1: con hallazgos de optimización (RF-18) el tipo nuevo se cuenta y se filtra como los
// otros dos. Esperados escritos a mano a partir de esta lista de 6 hallazgos.
describe("filtrarHallazgos con optimización (SP7-A18.1)", () => {
  const CON_OPT: H[] = [
    { id: "a", severidad: "baja", rf: "RF-18" },
    { id: "b", severidad: "alta", rf: "RF-14" },
    { id: "c", severidad: "media", rf: "RF-18", eje: "optimización" },
    { id: "d", severidad: "baja", rf: "RF-08" },
    { id: "e", severidad: "baja", rf: "RF-07", eje: "Optimización" },
    { id: "f", severidad: "media", rf: "RF-18", eje: "seguridad" },
  ];

  it("filtra por optimización con el RF o con el eje", () => {
    expect(ids(filtrarHallazgos(CON_OPT, [], "optimizacion"))).toEqual(["a", "c", "e"]);
    expect(ids(filtrarHallazgos(CON_OPT, ["baja"], "optimizacion"))).toEqual(["a", "e"]);
    expect(ids(filtrarHallazgos(CON_OPT, [], "seguridad"))).toEqual(["b", "f"]);
    expect(ids(filtrarHallazgos(CON_OPT, [], "buenas-practicas"))).toEqual(["d"]);
  });

  it("los tres conteos por tipo coinciden con sus renglones y suman la lista (RF-25)", () => {
    const conteos = contarPorTipo(CON_OPT);
    expect(conteos.map((c) => [c.tipo, c.total])).toEqual([
      ["buenas-practicas", 1],
      ["seguridad", 2],
      ["optimizacion", 3],
    ]);
    for (const c of conteos) {
      expect(filtrarHallazgos(CON_OPT, [], c.tipo)).toHaveLength(c.total);
    }
    expect(conteos.reduce((s, c) => s + c.total, 0)).toBe(CON_OPT.length);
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

type HallazgoTablero = Pick<
  Hallazgo,
  "id" | "archivo" | "linea" | "regla" | "rf" | "severidad" | "mensaje" | "eje"
>;

const TABLERO_MANUAL: HallazgoTablero[] = [
  {
    id: "h-critica",
    archivo: "src/tree/ruta-a.py",
    linea: 20,
    regla: "R01",
    rf: "RF-13",
    eje: "seguridad",
    severidad: "crítica",
    mensaje: "Inyección de SQL peligrosa",
  },
  {
    id: "h-alta-a",
    archivo: "src/b.py",
    linea: 8,
    regla: "R02",
    rf: "RF-09",
    eje: "buenas prácticas",
    severidad: "alta",
    mensaje: "Nombre poco descriptivo",
  },
  {
    id: "h-alta-b",
    archivo: "src/b.py",
    linea: 8,
    regla: "R01",
    rf: "RF-18",
    eje: "optimizacion",
    severidad: "alta",
    mensaje: "Optimización de la lista",
  },
  {
    id: "h-media",
    archivo: "src/z.py",
    linea: 20,
    regla: "R03",
    rf: "RF-14",
    severidad: "media",
    mensaje: "Credencial expuesta",
  },
  {
    id: "h-baja",
    archivo: "src/a.py",
    linea: 5,
    regla: "R04",
    rf: "RF-07",
    severidad: "baja",
    mensaje: "Docstring faltante",
  },
];

const idsTablero = (hallazgos: HallazgoTablero[]) => hallazgos.map((hallazgo) => hallazgo.id);

function calcularTira(filtros: EstadoFiltrosTablero, busqueda = "") {
  const filtrados = filtrarPorFiltrosTablero(TABLERO_MANUAL, filtros);
  const visibles = buscarHallazgos(filtrados, busqueda);
  const conteos = contarPorSeveridad(visibles);
  const conteosTipo = contarPorTipo(visibles);
  const texto = renderToStaticMarkup(
    createElement(FiltrosTablero, {
      conteos,
      conteosTipo,
      total: TABLERO_MANUAL.length,
      totalFiltrado: visibles.length,
      mostrando: visibles.length,
      mostrarBotonQuitar: visibles.length > 0,
      filtros,
      opcionesArchivos: [...new Set(TABLERO_MANUAL.map((hallazgo) => hallazgo.archivo))],
      opcionesReglas: [...new Set(TABLERO_MANUAL.map((hallazgo) => hallazgo.regla))],
      busqueda,
      orden: "severidad",
      onCambio: () => undefined,
      onBusqueda: () => undefined,
      onOrden: () => undefined,
      onQuitarFiltros: () => undefined,
    }),
  )
    .replace(/<[^>]*>/g, " ")
    .replace(/\s+/g, " ")
    .trim();

  return { visibles, conteos, conteosTipo, texto };
}

describe("tablero completo (SP9-A01)", () => {
  it("aplica eje, severidad, archivo y regla por separado y combinados", () => {
    expect(
      idsTablero(
        filtrarPorFiltrosTablero(TABLERO_MANUAL, {
          ...FILTROS_TABLERO_VACIOS,
          eje: "seguridad",
        }),
      ),
    ).toEqual(["h-critica", "h-media"]);
    expect(
      idsTablero(
        filtrarPorFiltrosTablero(TABLERO_MANUAL, {
          ...FILTROS_TABLERO_VACIOS,
          severidades: ["alta"],
        }),
      ),
    ).toEqual(["h-alta-a", "h-alta-b"]);
    expect(
      idsTablero(
        filtrarPorFiltrosTablero(TABLERO_MANUAL, {
          ...FILTROS_TABLERO_VACIOS,
          archivo: "src/b.py",
        }),
      ),
    ).toEqual(["h-alta-a", "h-alta-b"]);
    expect(
      idsTablero(
        filtrarPorFiltrosTablero(TABLERO_MANUAL, {
          ...FILTROS_TABLERO_VACIOS,
          regla: "R01",
        }),
      ),
    ).toEqual(["h-critica", "h-alta-b"]);
    expect(
      idsTablero(
        filtrarPorFiltrosTablero(TABLERO_MANUAL, {
          eje: "optimizacion",
          severidades: ["alta"],
          archivo: "src/b.py",
          regla: "R01",
        }),
      ),
    ).toEqual(["h-alta-b"]);
  });

  it("lee severidades múltiples e ignora valores desconocidos en la URL", () => {
    const estado = leerEstadoTablero(
      "eje=no-existe&severidad=alta,desconocida,baja&archivo=no.py&regla=R99&orden=no-existe",
      TABLERO_MANUAL,
    );

    expect(estado).toEqual({
      filtros: {
        eje: null,
        severidades: ["alta", "baja"],
        archivo: null,
        regla: null,
      },
      busqueda: "",
      orden: "severidad",
    });
    expect(
      idsTablero(filtrarPorFiltrosTablero(TABLERO_MANUAL, estado.filtros)),
    ).toEqual(["h-alta-a", "h-alta-b", "h-baja"]);
  });

  it("busca por mensaje y archivo sin distinguir mayúsculas ni acentos", () => {
    const rutaAcentuada: HallazgoTablero = {
      id: "h-ruta-acento",
      archivo: "src/Árbol/ruta-a.py",
      linea: 1,
      regla: "R05",
      rf: "RF-07",
      severidad: "baja",
      mensaje: "Archivo de prueba",
    };

    expect(idsTablero(buscarHallazgos(TABLERO_MANUAL, "INYECCION DE SQL"))).toEqual(["h-critica"]);
    expect(idsTablero(buscarHallazgos([rutaAcentuada], "ARBOL"))).toEqual(["h-ruta-acento"]);
    expect(idsTablero(buscarHallazgos(TABLERO_MANUAL, "sin coincidencias"))).toEqual([]);
  });

  it("ordena por severidad, archivo y línea con empates estables", () => {
    expect(idsTablero(ordenarHallazgos(TABLERO_MANUAL, "severidad"))).toEqual([
      "h-critica",
      "h-alta-a",
      "h-alta-b",
      "h-media",
      "h-baja",
    ]);
    expect(idsTablero(ordenarHallazgos(TABLERO_MANUAL, "archivo"))).toEqual([
      "h-baja",
      "h-alta-a",
      "h-alta-b",
      "h-critica",
      "h-media",
    ]);
    expect(idsTablero(ordenarHallazgos(TABLERO_MANUAL, "linea"))).toEqual([
      "h-baja",
      "h-alta-a",
      "h-alta-b",
      "h-critica",
      "h-media",
    ]);
  });

  it("mantiene los conteos de la tira iguales a la lista, con y sin filtros y búsqueda", () => {
    const completa = calcularTira(FILTROS_TABLERO_VACIOS);
    const filtrada = calcularTira(
      { ...FILTROS_TABLERO_VACIOS, eje: "seguridad", severidades: ["media"] },
      "CREDENCIAL",
    );

    expect(completa.visibles).toHaveLength(5);
    expect(Object.values(completa.conteos).reduce((suma, total) => suma + total, 0)).toBe(5);
    expect(completa.conteosTipo.reduce((suma, conteo) => suma + conteo.total, 0)).toBe(5);
    expect(completa.texto).toContain("Mostrando 5 de 5");

    expect(idsTablero(filtrada.visibles)).toEqual(["h-media"]);
    expect(Object.values(filtrada.conteos).reduce((suma, total) => suma + total, 0)).toBe(1);
    expect(filtrada.conteosTipo.reduce((suma, conteo) => suma + conteo.total, 0)).toBe(1);
    expect(filtrada.texto).toContain("Mostrando 1 de 5");
  });

  it("representa cero resultados y quitar filtros conserva el orden", () => {
    const estado: EstadoTablero = {
      filtros: {
        eje: "seguridad",
        severidades: ["alta"],
        archivo: "src/a.py",
        regla: "R99",
      },
      busqueda: "texto inexistente",
      orden: "archivo",
    };
    const vacia = calcularTira(estado.filtros, estado.busqueda);
    const limpio = limpiarFiltrosYBusqueda(estado);

    expect(vacia.visibles).toEqual([]);
    expect(Object.values(vacia.conteos).reduce((suma, total) => suma + total, 0)).toBe(0);
    expect(vacia.conteosTipo.reduce((suma, conteo) => suma + conteo.total, 0)).toBe(0);
    expect(vacia.texto).toContain("Mostrando 0 de 5");
    expect(limpio).toEqual({
      filtros: FILTROS_TABLERO_VACIOS,
      busqueda: "",
      orden: "archivo",
    });
  });

  it("serializa y restaura filtros, búsqueda y orden conservando otros parámetros", () => {
    const estado: EstadoTablero = {
      filtros: {
        eje: "seguridad",
        severidades: ["critica", "alta"],
        archivo: "src/tree/ruta-a.py",
        regla: "R01",
      },
      busqueda: "inyección SQL",
      orden: "linea",
    };
    const consulta = consultaConEstadoTablero("proyecto=42&origen=tablero", estado);
    const parametros = new URLSearchParams(consulta);

    expect(parametros.get("proyecto")).toBe("42");
    expect(parametros.get("origen")).toBe("tablero");
    expect(parametros.get("eje")).toBe("seguridad");
    expect(parametros.get("severidad")).toBe("critica,alta");
    expect(parametros.get("archivo")).toBe("src/tree/ruta-a.py");
    expect(parametros.get("regla")).toBe("R01");
    expect(parametros.get("q")).toBe("inyección SQL");
    expect(parametros.get("orden")).toBe("linea");
    expect(leerEstadoTablero(consulta, TABLERO_MANUAL)).toEqual(estado);
  });
});

// S042-P3 (k): desde #378 el motor reporta dependencias vulnerables (RF-17) en requirements.txt.
// Esperados escritos a mano.
describe("hallazgo RF-17 en requirements.txt", () => {
  const CON_DEPENDENCIA: H[] = [
    { id: "x", severidad: "crítica", rf: "RF-17" },
    { id: "y", severidad: "baja", rf: "RF-09" },
  ];

  it("cuenta y filtra como seguridad", () => {
    expect(tipoDe({ rf: "RF-17" })).toBe("seguridad");
    expect(ids(filtrarHallazgos(CON_DEPENDENCIA, [], "seguridad"))).toEqual(["x"]);
    const seguridad = contarPorTipo(CON_DEPENDENCIA).find((c) => c.tipo === "seguridad");
    expect(seguridad).toEqual({ tipo: "seguridad", total: 1, porRf: [{ rf: "RF-17", total: 1 }] });
  });

  it("su tipo tiene nombre", () => {
    expect(nombreRf("RF-17")).toBe("RF-17 Dependencias vulnerables");
  });

  it("no admite alternativas con IA: no es un archivo de Python", () => {
    expect(admiteAlternativas({ archivo: "requirements.txt" })).toBe(false);
    expect(admiteAlternativas({ archivo: "servicios/requirements.txt" })).toBe(false);
    expect(admiteAlternativas({ archivo: "app/pagos.py" })).toBe(true);
    expect(admiteAlternativas({ archivo: "APP/PAGOS.PY" })).toBe(true);
  });
});
