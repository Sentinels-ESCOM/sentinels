import { describe, expect, it, vi } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  armarArbol,
  debeAvisarAlSalir,
  guardarArchivo,
  hallazgosPorArchivo,
  hayCambiosSinGuardar,
  lineasCambiadas,
  reducirEditor,
  textoCambiosSinGuardar,
  type EstadoEditor,
} from "./editor";

// S033-P5 (SP8-A32.2, design/pantallas/sp08 §10). Esperados escritos a mano.

describe("armarArbol", () => {
  it("arma carpetas desde las rutas, carpetas primero, y solo los .py son editables", () => {
    const arbol = armarArbol([
      { ruta: "punto-de-venta/main.py" },
      { ruta: "punto-de-venta/servicios/tickets.py" },
      { ruta: "punto-de-venta/servicios/cobro.py" },
      { ruta: "punto-de-venta/inventario.py" },
      { ruta: "LEEME.md" },
    ]);

    expect(arbol).toEqual([
      {
        tipo: "carpeta",
        nombre: "punto-de-venta",
        ruta: "punto-de-venta",
        hijos: [
          {
            tipo: "carpeta",
            nombre: "servicios",
            ruta: "punto-de-venta/servicios",
            hijos: [
              { tipo: "archivo", nombre: "cobro.py", ruta: "punto-de-venta/servicios/cobro.py", editable: true },
              { tipo: "archivo", nombre: "tickets.py", ruta: "punto-de-venta/servicios/tickets.py", editable: true },
            ],
          },
          { tipo: "archivo", nombre: "inventario.py", ruta: "punto-de-venta/inventario.py", editable: true },
          { tipo: "archivo", nombre: "main.py", ruta: "punto-de-venta/main.py", editable: true },
        ],
      },
      { tipo: "archivo", nombre: "LEEME.md", ruta: "LEEME.md", editable: false },
    ]);
  });

  it("sin archivos, árbol vacío", () => {
    expect(armarArbol([])).toEqual([]);
  });
});

describe("lineasCambiadas", () => {
  it("sin cambios: ninguna", () => {
    expect(lineasCambiadas("a\nb\nc", "a\nb\nc")).toEqual({ lineas: [], total: 0 });
  });

  it("tres líneas cambiadas en medio (como en la imagen: 16, 17 y 18)", () => {
    const guardado = ["x", "def total(productos):", "    pass", "    return 0", "fin"].join("\n");
    const actual = ["x", "def total(productos):", "    suma = 0", "    for p in productos:", "        suma += p", "fin"].join("\n");

    expect(lineasCambiadas(guardado, actual)).toEqual({ lineas: [3, 4, 5], total: 3 });
  });

  it("una línea agregada al final", () => {
    expect(lineasCambiadas("a\nb", "a\nb\nc")).toEqual({ lineas: [3], total: 1 });
  });

  it("dos líneas borradas cuentan aunque no quede ninguna línea marcada", () => {
    expect(lineasCambiadas("a\nb\nc\nd", "a\nd")).toEqual({ lineas: [], total: 2 });
  });

  it("dos líneas cambiadas separadas por 11 iguales cuentan 2, no el tramo de en medio", () => {
    const guardado = Array.from({ length: 14 }, (_, i) => `linea ${i + 1}`);
    const actual = [...guardado];
    actual[1] = "linea 2 editada";
    actual[13] = "linea 14 editada";

    expect(lineasCambiadas(guardado.join("\n"), actual.join("\n"))).toEqual({ lineas: [2, 14], total: 2 });
  });

  it("una línea insertada en medio: cuenta 1 y marca esa línea", () => {
    expect(lineasCambiadas("a\nb\nc\nd", "a\nb\nX\nc\nd")).toEqual({ lineas: [3], total: 1 });
  });

  it("una línea borrada: cuenta 1 y no hay línea nueva que marcar", () => {
    expect(lineasCambiadas("a\nb\nc\nd", "a\nb\nd")).toEqual({ lineas: [], total: 1 });
  });

  it("una línea cambiada y otra insertada lejos: 2", () => {
    const guardado = ["l1", "l2", "l3", "l4", "l5", "l6", "l7", "l8", "l9", "l10"].join("\n");
    const actual = ["l1", "L2x", "l3", "l4", "l5", "l6", "l7", "l8", "l9", "nueva", "l10"].join("\n");

    expect(lineasCambiadas(guardado, actual)).toEqual({ lineas: [2, 10], total: 2 });
  });

  it("un cambio de una sola línea cuenta 1 (no 2)", () => {
    expect(lineasCambiadas("a\nb\nc", "a\nB\nc")).toEqual({ lineas: [2], total: 1 });
  });

  it("sobre el tope de costo (2001 x 2001 líneas) conserva el cálculo por prefijo y sufijo", () => {
    const guardado = Array.from({ length: 2001 }, (_, i) => `l${i + 1}`);
    const actual = [...guardado];
    actual[1] = "cambio A";
    actual[1999] = "cambio B";
    const r = lineasCambiadas(guardado.join("\n"), actual.join("\n"));

    // Con el cálculo de respaldo todo el tramo 2..2000 cuenta como cambiado.
    expect(r.total).toBe(1999);
    expect(r.lineas[0]).toBe(2);
    expect(r.lineas[r.lineas.length - 1]).toBe(2000);
  });

  it("justo bajo el tope (2000 x 2000) sí cuenta por diferencias", () => {
    const guardado = Array.from({ length: 2000 }, (_, i) => `l${i + 1}`);
    const actual = [...guardado];
    actual[1] = "cambio A";
    actual[1998] = "cambio B";

    expect(lineasCambiadas(guardado.join("\n"), actual.join("\n"))).toEqual({ lineas: [2, 1999], total: 2 });
  });

  it("el texto de la barra de estado", () => {
    expect(textoCambiosSinGuardar(3)).toBe("3 líneas cambiadas sin guardar");
    expect(textoCambiosSinGuardar(1)).toBe("1 línea cambiada sin guardar");
  });
});

describe("hallazgosPorArchivo", () => {
  it("cuenta críticas y altas por archivo y ordena por severidad y línea", () => {
    const mapa = hallazgosPorArchivo([
      { id: "1", archivo: "inventario.py", linea: 15, regla: "D103", mensaje: "docstring", severidad: "media" },
      { id: "2", archivo: "inventario.py", linea: 11, regla: "S608", mensaje: "SQL", severidad: "crítica" },
      { id: "3", archivo: "inventario.py", linea: 5, regla: "S105", mensaje: "clave", severidad: "alta" },
      { id: "4", archivo: "main.py", linea: 2, regla: "S105", mensaje: "clave", severidad: "alta" },
    ]);

    const inv = mapa.get("inventario.py")!;
    expect([inv.criticas, inv.altas]).toEqual([1, 1]);
    expect(inv.hallazgos.map((h) => [h.severidad, h.linea])).toEqual([
      ["critica", 11],
      ["alta", 5],
      ["media", 15],
    ]);
    expect([mapa.get("main.py")!.criticas, mapa.get("main.py")!.altas]).toEqual([0, 1]);
  });
});

describe("guardarArchivo", () => {
  const datos = { proyectoId: "p-1", ruta: "app.py", contenido: "x = 2\n", version: 3 };

  it("«Guardar versión N+1»: PUT con la versión abierta y nada más", async () => {
    const pedir = vi.fn().mockResolvedValueOnce({ ruta: "app.py", lineas: 1, version: 4 });

    const r = await guardarArchivo(pedir, { ...datos, analizar: false });

    expect(r).toEqual({ tipo: "guardado", version: 4, analizado: false, errorAnalisis: null });
    expect(pedir).toHaveBeenCalledTimes(1);
    const [ruta, init] = pedir.mock.calls[0];
    expect(ruta).toBe("/proyectos/p-1/archivos/contenido");
    expect(init.method).toBe("PUT");
    expect(JSON.parse(init.body)).toEqual({ ruta: "app.py", contenido: "x = 2\n", version: 3 });
  });

  it("«Guardar y analizar»: PUT y después POST …/analisis", async () => {
    const pedir = vi.fn().mockResolvedValueOnce({ version: 4 }).mockResolvedValueOnce({ analisis_id: "a" });

    const r = await guardarArchivo(pedir, { ...datos, analizar: true });

    expect(r).toEqual({ tipo: "guardado", version: 4, analizado: true, errorAnalisis: null });
    expect(pedir.mock.calls.map(([ruta, init]) => [ruta, init?.method])).toEqual([
      ["/proyectos/p-1/archivos/contenido", "PUT"],
      ["/proyectos/p-1/analisis", "POST"],
    ]);
  });

  it("409: no analiza, lee la versión vigente y devuelve el mensaje del conflicto", async () => {
    const pedir = vi
      .fn()
      .mockRejectedValueOnce(new ErrorApi("conflicto", 409))
      .mockResolvedValueOnce({ archivos: [], version: 5 });

    const r = await guardarArchivo(pedir, { ...datos, analizar: true });

    expect(r).toEqual({
      tipo: "conflicto",
      versionActual: 5,
      mensaje: "Alguien guardó otra versión mientras editabas. Copia tus cambios y recarga para ver la versión 5.",
    });
    expect(pedir.mock.calls.map(([ruta, init]) => [ruta, init?.method])).toEqual([
      ["/proyectos/p-1/archivos/contenido", "PUT"],
      ["/proyectos/p-1/archivos", undefined],
    ]);
  });

  it("422: el mensaje de la API, sin analizar", async () => {
    const pedir = vi.fn().mockRejectedValueOnce(new ErrorApi("El archivo pesa más de 200 KB.", 422));

    expect(await guardarArchivo(pedir, { ...datos, analizar: true })).toEqual({
      tipo: "error",
      mensaje: "El archivo pesa más de 200 KB.",
    });
    expect(pedir).toHaveBeenCalledTimes(1);
  });

  it("si el análisis falla, lo guardado se queda y se dice", async () => {
    const pedir = vi.fn().mockResolvedValueOnce({ version: 4 }).mockRejectedValueOnce(new ErrorApi("motor caído", 503));

    expect(await guardarArchivo(pedir, { ...datos, analizar: true })).toEqual({
      tipo: "guardado",
      version: 4,
      analizado: false,
      errorAnalisis: "motor caído",
    });
  });
});

describe("reducirEditor", () => {
  const base: EstadoEditor = { version: 3, abiertos: [], activo: null, conflicto: null, vista: null };
  const conCambio = reducirEditor(
    reducirEditor(base, { tipo: "abrir", ruta: "app.py", contenido: "x = 1\n" }),
    { tipo: "editar", ruta: "app.py", contenido: "x = 2\n" },
  );

  it("abrir y editar deja cambios sin guardar", () => {
    expect(conCambio.activo).toBe("app.py");
    expect(hayCambiosSinGuardar(conCambio)).toBe(true);
  });

  it("el 409 conserva lo escrito y muestra el mensaje", () => {
    const tras409 = reducirEditor(conCambio, { tipo: "conflicto", mensaje: "Alguien guardó otra versión…" });

    expect(tras409.abiertos[0].actual).toBe("x = 2\n");
    expect(tras409.conflicto).toBe("Alguien guardó otra versión…");
    expect(tras409.version).toBe(3);
  });

  it("«Descartar cambios» vuelve al contenido guardado", () => {
    const descartado = reducirEditor(conCambio, { tipo: "descartar", ruta: "app.py" });

    expect(descartado.abiertos[0].actual).toBe("x = 1\n");
    expect(hayCambiosSinGuardar(descartado)).toBe(false);
  });

  it("guardar sube la versión y lo escrito pasa a ser lo guardado", () => {
    const guardado = reducirEditor(conCambio, { tipo: "guardado", ruta: "app.py", version: 4 });

    expect(guardado.version).toBe(4);
    expect(guardado.abiertos[0]).toEqual({ ruta: "app.py", guardado: "x = 2\n", actual: "x = 2\n" });
    expect(hayCambiosSinGuardar(guardado)).toBe(false);
  });
});

describe("debeAvisarAlSalir", () => {
  const origen = "https://sentinels.example";
  const pagina = "/proyectos/p-1/codigo";

  it("con cambios, avisa al ir a otra ruta interna o a otro sitio", () => {
    expect(debeAvisarAlSalir(true, "/inicio", pagina, origen)).toBe(true);
    expect(debeAvisarAlSalir(true, "/proyectos/p-1", pagina, origen)).toBe(true);
    expect(debeAvisarAlSalir(true, "https://otro.example/x", pagina, origen)).toBe(true);
  });

  it("sin cambios, o dentro de la misma página, no avisa", () => {
    expect(debeAvisarAlSalir(false, "/inicio", pagina, origen)).toBe(false);
    expect(debeAvisarAlSalir(true, "/proyectos/p-1/codigo#linea", pagina, origen)).toBe(false);
    expect(debeAvisarAlSalir(true, null, pagina, origen)).toBe(false);
  });
});
