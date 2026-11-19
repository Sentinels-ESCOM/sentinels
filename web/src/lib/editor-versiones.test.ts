import { EditorState } from "@codemirror/state";
import { EditorView } from "@codemirror/view";
import { describe, expect, it, vi } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  compararConVigente,
  hayCambiosSinGuardar,
  leerVersionArchivo,
  reducirEditor,
  textoComparacion,
  type EstadoEditor,
} from "./editor";
import { extensionesSoloLectura } from "./editor-solo-lectura";

// SP9-A20.2: ver una versión anterior del archivo, en solo lectura, y compararla con la vigente.
// Esperados escritos a mano.

describe("leerVersionArchivo", () => {
  it("«Ver» llama a la ruta nueva con la versión y la ruta (codificada)", async () => {
    const pedir = vi.fn().mockResolvedValue({
      version: 1,
      ruta: "pv/app.py",
      contenido: "x = 1\n",
      lineas: 1,
      guardado_en: "2026-11-18T20:00:00Z",
    });

    const r = await leerVersionArchivo(pedir, { proyectoId: "p-1", version: 1, ruta: "pv/app.py" });

    expect(pedir).toHaveBeenCalledTimes(1);
    expect(pedir).toHaveBeenCalledWith("/proyectos/p-1/versiones/1/contenido?ruta=pv%2Fapp.py");
    expect(r).toEqual({ tipo: "ok", contenido: "x = 1\n", guardadoEn: "2026-11-18T20:00:00Z" });
  });

  it("un 404 es «esa versión no tiene el archivo»", async () => {
    const pedir = vi.fn().mockRejectedValue(new ErrorApi("Esa versión del archivo no existe en el proyecto.", 404));

    expect(await leerVersionArchivo(pedir, { proyectoId: "p-1", version: 7, ruta: "app.py" })).toEqual({
      tipo: "sin_archivo",
    });
  });

  it("otro error devuelve su mensaje para «Reintentar»", async () => {
    const pedir = vi.fn().mockRejectedValue(new ErrorApi("El servicio externo no respondió.", 503));

    expect(await leerVersionArchivo(pedir, { proyectoId: "p-1", version: 1, ruta: "app.py" })).toEqual({
      tipo: "error",
      mensaje: "El servicio externo no respondió.",
    });
  });

  it("una respuesta sin contenido de texto es un error, no un archivo vacío", async () => {
    const pedir = vi.fn().mockResolvedValue({ version: 1, ruta: "app.py" });

    expect((await leerVersionArchivo(pedir, { proyectoId: "p-1", version: 1, ruta: "app.py" })).tipo).toBe("error");
  });
});

describe("comparación con la versión vigente", () => {
  it("la versión tiene 2 líneas distintas de la vigente: total 2 y esas dos marcadas", () => {
    const vigente = "a\nb\nc\nd\ne";
    const deLaVersion = "a\nB\nc\nd\nE";

    expect(compararConVigente(vigente, deLaVersion)).toEqual({ lineas: [2, 5], total: 2 });
  });

  it("usa la misma cuenta por diferencias del editor: dos cambios lejanos no cuentan lo de en medio", () => {
    const vigente = Array.from({ length: 14 }, (_, i) => `l${i + 1}`);
    const deLaVersion = [...vigente];
    deLaVersion[1] = "vieja 2";
    deLaVersion[13] = "vieja 14";

    expect(compararConVigente(vigente.join("\n"), deLaVersion.join("\n"))).toEqual({ lineas: [2, 14], total: 2 });
  });

  it("sin diferencias: 0", () => {
    expect(compararConVigente("x = 1\n", "x = 1\n")).toEqual({ lineas: [], total: 0 });
  });

  it("los textos de la comparación", () => {
    expect(textoComparacion(2, 3)).toBe("2 líneas distintas de la versión vigente (3).");
    expect(textoComparacion(1, 3)).toBe("1 línea distinta de la versión vigente (3).");
    expect(textoComparacion(0, 3)).toBe("Igual a la versión vigente (3).");
  });
});

describe("la vista de una versión en el reducer del editor", () => {
  const base: EstadoEditor = { version: 3, abiertos: [], activo: null, conflicto: null, vista: null };
  const conCambio = reducirEditor(
    reducirEditor(base, { tipo: "abrir", ruta: "app.py", contenido: "x = 1\n" }),
    { tipo: "editar", ruta: "app.py", contenido: "x = 2\n" },
  );
  const viendo = reducirEditor(conCambio, { tipo: "ver_version", version: 1, ruta: "app.py", guardadoEn: "2026-11-18T20:00:00Z" });

  it("«Ver» abre la versión en estado cargando, sin tocar los textos abiertos", () => {
    expect(viendo.vista).toEqual({
      version: 1,
      ruta: "app.py",
      guardadoEn: "2026-11-18T20:00:00Z",
      carga: { tipo: "cargando" },
    });
    expect(viendo.abiertos).toBe(conCambio.abiertos);
  });

  it("al llegar el contenido, la vista queda lista con el texto de esa versión", () => {
    const lista = reducirEditor(viendo, {
      tipo: "version_leida",
      version: 1,
      ruta: "app.py",
      resultado: { tipo: "ok", contenido: "x = 0\n", guardadoEn: "2026-11-18T20:01:00Z" },
    });

    expect(lista.vista?.carga).toEqual({ tipo: "listo", contenido: "x = 0\n" });
    expect(lista.vista?.guardadoEn).toBe("2026-11-18T20:01:00Z");
  });

  it("un 404 deja «sin archivo» y un error deja su mensaje (para «Reintentar»)", () => {
    const sin = reducirEditor(viendo, {
      tipo: "version_leida",
      version: 1,
      ruta: "app.py",
      resultado: { tipo: "sin_archivo" },
    });
    const error = reducirEditor(viendo, {
      tipo: "version_leida",
      version: 1,
      ruta: "app.py",
      resultado: { tipo: "error", mensaje: "No respondió." },
    });

    expect(sin.vista?.carga).toEqual({ tipo: "sin_archivo" });
    expect(error.vista?.carga).toEqual({ tipo: "error", mensaje: "No respondió." });
  });

  it("«Volver a la actual» conserva el texto sin guardar", () => {
    const lista = reducirEditor(viendo, {
      tipo: "version_leida",
      version: 1,
      ruta: "app.py",
      resultado: { tipo: "ok", contenido: "x = 0\n", guardadoEn: "2026-11-18T20:01:00Z" },
    });

    const devuelta = reducirEditor(lista, { tipo: "volver" });

    expect(devuelta.vista).toBeNull();
    expect(devuelta.abiertos).toEqual([{ ruta: "app.py", guardado: "x = 1\n", actual: "x = 2\n" }]);
    expect(hayCambiosSinGuardar(devuelta)).toBe(true);
    expect(devuelta.activo).toBe("app.py");
    expect(devuelta.version).toBe(3);
  });

  it("una respuesta tardía de una vista que ya se cerró no la vuelve a abrir", () => {
    const cerrada = reducirEditor(viendo, { tipo: "volver" });

    const tarde = reducirEditor(cerrada, {
      tipo: "version_leida",
      version: 1,
      ruta: "app.py",
      resultado: { tipo: "ok", contenido: "x = 0\n", guardadoEn: "" },
    });

    expect(tarde.vista).toBeNull();
  });

  it("una respuesta de otra versión no pisa la que se está viendo", () => {
    const otra = reducirEditor(viendo, {
      tipo: "version_leida",
      version: 2,
      ruta: "app.py",
      resultado: { tipo: "ok", contenido: "otra\n", guardadoEn: "" },
    });

    expect(otra.vista?.carga).toEqual({ tipo: "cargando" });
  });

  it("ir a otra pestaña cierra la vista de la versión", () => {
    expect(reducirEditor(viendo, { tipo: "activar", ruta: "app.py" }).vista).toBeNull();
  });
});

describe("el visor de una versión no se puede editar", () => {
  it("con las extensiones de solo lectura el documento es de solo lectura y no es editable", () => {
    const estado = EditorState.create({ doc: "x = 0\n", extensions: extensionesSoloLectura() });

    expect(estado.readOnly).toBe(true);
    expect(estado.facet(EditorView.editable)).toBe(false);
  });

  it("control positivo: sin ellas el editor sí se puede editar", () => {
    const estado = EditorState.create({ doc: "x = 0\n" });

    expect(estado.readOnly).toBe(false);
    expect(estado.facet(EditorView.editable)).toBe(true);
  });
});
