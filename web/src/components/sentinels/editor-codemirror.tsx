"use client";

import { useEffect, useRef } from "react";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { python } from "@codemirror/lang-python";
import { HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { EditorState, RangeSet, StateEffect, StateField, type Extension } from "@codemirror/state";
import {
  Decoration,
  type DecorationSet,
  EditorView,
  GutterMarker,
  gutter,
  keymap,
  lineNumbers,
} from "@codemirror/view";
import { tags } from "@lezer/highlight";
import type { Severidad } from "@/components/sentinels/badge-severidad";
import { extensionesSoloLectura } from "@/lib/editor-solo-lectura";

// Editor de código (SP8-A32.2; design/pantallas/sp08 §10). CodeMirror 6 sin temas de terceros: los
// colores son las variables de los tokens de globals.css (codigo-*, severidades), nunca el hex, así
// el modo oscuro sale solo. Se carga con next/dynamic (ssr: false) solo en /proyectos/[id]/codigo.
// El contenido es DATO: CodeMirror solo lo muestra y lo edita; nada lo evalúa.

export type MarcaHallazgo = { linea: number; severidad: Severidad; regla: string };

const COLOR_SEVERIDAD: Record<Severidad, string> = {
  critica: "var(--color-critica)",
  alta: "var(--color-alta)",
  media: "var(--color-media)",
  baja: "var(--color-baja)",
};

class MarcaMargen extends GutterMarker {
  constructor(
    readonly severidad: Severidad,
    readonly regla: string,
  ) {
    super();
  }
  eq(otra: MarcaMargen) {
    return otra.severidad === this.severidad && otra.regla === this.regla;
  }
  toDOM() {
    const marca = document.createElement("span");
    marca.className = "cm-marca-hallazgo";
    marca.title = this.regla;
    marca.setAttribute("aria-label", `Hallazgo ${this.regla}`);
    marca.style.background = COLOR_SEVERIDAD[this.severidad];
    return marca;
  }
}

const fijarMarcas = StateEffect.define<MarcaHallazgo[]>();
const fijarCambiadas = StateEffect.define<number[]>();

function lineaSegura(estado: EditorState, numero: number) {
  return estado.doc.line(Math.min(Math.max(numero, 1), estado.doc.lines));
}

/** Las marcas del margen (una por línea: la más grave) y el fondo de las líneas críticas. */
const campoMarcas = StateField.define<{ margen: RangeSet<GutterMarker>; fondo: DecorationSet }>({
  create: () => ({ margen: RangeSet.empty, fondo: Decoration.none }),
  update(valor, tr) {
    let siguiente = { margen: valor.margen.map(tr.changes), fondo: valor.fondo.map(tr.changes) };
    for (const efecto of tr.effects) {
      if (!efecto.is(fijarMarcas)) continue;
      const porLinea = new Map<number, MarcaHallazgo>();
      const orden: Severidad[] = ["critica", "alta", "media", "baja"];
      for (const m of efecto.value) {
        if (m.linea < 1 || m.linea > tr.state.doc.lines) continue;
        const ya = porLinea.get(m.linea);
        if (!ya || orden.indexOf(m.severidad) < orden.indexOf(ya.severidad)) porLinea.set(m.linea, m);
      }
      const lineas = [...porLinea.keys()].sort((a, b) => a - b);
      siguiente = {
        margen: RangeSet.of(
          lineas.map((n) => {
            const m = porLinea.get(n)!;
            return new MarcaMargen(m.severidad, m.regla).range(lineaSegura(tr.state, n).from);
          }),
        ),
        fondo: Decoration.set(
          lineas
            .filter((n) => porLinea.get(n)!.severidad === "critica")
            .map((n) => Decoration.line({ class: "cm-linea-critica" }).range(lineaSegura(tr.state, n).from)),
        ),
      };
    }
    return siguiente;
  },
  provide: (campo) => EditorView.decorations.from(campo, (v) => v.fondo),
});

/** Barra codigo-agregado en las líneas cambiadas sin guardar. */
const campoCambiadas = StateField.define<DecorationSet>({
  create: () => Decoration.none,
  update(valor, tr) {
    let siguiente = valor.map(tr.changes);
    for (const efecto of tr.effects) {
      if (!efecto.is(fijarCambiadas)) continue;
      siguiente = Decoration.set(
        efecto.value
          .filter((n) => n >= 1 && n <= tr.state.doc.lines)
          .map((n) => Decoration.line({ class: "cm-linea-cambiada" }).range(tr.state.doc.line(n).from)),
      );
    }
    return siguiente;
  },
  provide: (campo) => EditorView.decorations.from(campo),
});

const margenMarcas = gutter({
  class: "cm-margen-marcas",
  markers: (view) => view.state.field(campoMarcas).margen,
});

const tema = EditorView.theme({
  "&": {
    height: "100%",
    backgroundColor: "var(--color-codigo-fondo)",
    color: "var(--color-codigo-texto)",
    fontSize: "13px",
  },
  ".cm-scroller": { fontFamily: "var(--font-mono)", lineHeight: "20px" },
  ".cm-content": { caretColor: "var(--color-codigo-agregado)", padding: "12px 0" },
  ".cm-cursor, .cm-dropCursor": { borderLeftColor: "var(--color-codigo-agregado)", borderLeftWidth: "2px" },
  "&.cm-focused": { outline: "2px solid var(--color-foco)", outlineOffset: "-2px" },
  "&.cm-focused .cm-selectionBackground, .cm-selectionBackground, ::selection": {
    backgroundColor: "var(--color-codigo-linea-resaltada)",
  },
  ".cm-gutters": {
    backgroundColor: "var(--color-codigo-fondo)",
    color: "var(--color-codigo-numero)",
    border: "none",
  },
  ".cm-lineNumbers .cm-gutterElement": { minWidth: "32px", padding: "0 16px 0 0", textAlign: "right" },
  ".cm-margen-marcas .cm-gutterElement": { width: "16px", display: "flex", justifyContent: "center", alignItems: "center" },
  ".cm-marca-hallazgo": { display: "inline-block", width: "6px", height: "14px", borderRadius: "2px" },
  ".cm-linea-critica": { backgroundColor: "color-mix(in srgb, var(--color-critica) 12%, transparent)" },
  ".cm-linea-cambiada": {
    backgroundColor: "color-mix(in srgb, var(--color-codigo-agregado) 10%, transparent)",
    boxShadow: "inset 2px 0 0 var(--color-codigo-agregado)",
  },
  ".cm-activeLineGutter": { backgroundColor: "transparent" },
});

// Resaltado de Python con los mismos tokens del bloque de código del sistema.
const resaltado = HighlightStyle.define([
  { tag: [tags.keyword, tags.controlKeyword, tags.definitionKeyword, tags.moduleKeyword], color: "var(--color-codigo-agregado)" },
  { tag: [tags.comment, tags.lineComment], color: "var(--color-codigo-numero)", fontStyle: "italic" },
  { tag: [tags.function(tags.definition(tags.variableName)), tags.definition(tags.className)], fontWeight: "600" },
]);

export type PosicionCursor = { linea: number; columna: number };

export default function EditorCodeMirror({
  valor,
  etiqueta,
  marcas,
  cambiadas,
  irA,
  soloLectura = false,
  onCambio,
  onCursor,
}: {
  valor: string;
  /** Nombre accesible del área de edición, p. ej. «Código de inventario.py». */
  etiqueta: string;
  marcas: MarcaHallazgo[];
  cambiadas: number[];
  /** Cada vez que cambia `pedido`, se va a `linea` y se enfoca el editor. */
  irA: { linea: number; pedido: number } | null;
  /** Visor de una versión anterior (SP9-A20.2): no se puede editar. Se fija al crear; el padre cambia `key`. */
  soloLectura?: boolean;
  onCambio: (texto: string) => void;
  onCursor: (posicion: PosicionCursor) => void;
}) {
  const contenedor = useRef<HTMLDivElement>(null);
  const vista = useRef<EditorView | null>(null);
  const callbacks = useRef({ onCambio, onCursor });
  callbacks.current = { onCambio, onCursor };

  useEffect(() => {
    if (!contenedor.current) return;
    const extensiones: Extension[] = [
      lineNumbers(),
      margenMarcas,
      campoMarcas,
      campoCambiadas,
      history(),
      // Tab indenta; para salir del editor con el teclado: Escape y luego Tab (CodeMirror).
      keymap.of([...defaultKeymap, ...historyKeymap, indentWithTab]),
      python(),
      syntaxHighlighting(resaltado),
      tema,
      ...(soloLectura ? extensionesSoloLectura() : []),
      EditorView.contentAttributes.of({ "aria-label": etiqueta }),
      EditorView.updateListener.of((u) => {
        if (u.docChanged) callbacks.current.onCambio(u.state.doc.toString());
        if (u.docChanged || u.selectionSet) {
          const cabeza = u.state.selection.main.head;
          const linea = u.state.doc.lineAt(cabeza);
          callbacks.current.onCursor({ linea: linea.number, columna: cabeza - linea.from + 1 });
        }
      }),
    ];
    const v = new EditorView({ parent: contenedor.current, state: EditorState.create({ doc: valor, extensions: extensiones }) });
    vista.current = v;
    return () => {
      v.destroy();
      vista.current = null;
    };
    // Se crea una vez por archivo: el padre le pone `key` con la ruta.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // «Descartar cambios» y otros cambios desde fuera: se reemplaza el texto si no coincide.
  useEffect(() => {
    const v = vista.current;
    if (!v || v.state.doc.toString() === valor) return;
    v.dispatch({ changes: { from: 0, to: v.state.doc.length, insert: valor } });
  }, [valor]);

  useEffect(() => {
    vista.current?.dispatch({ effects: fijarMarcas.of(marcas) });
  }, [marcas]);

  useEffect(() => {
    vista.current?.dispatch({ effects: fijarCambiadas.of(cambiadas) });
  }, [cambiadas]);

  useEffect(() => {
    const v = vista.current;
    if (!v || !irA) return;
    const linea = lineaSegura(v.state, irA.linea);
    v.dispatch({ selection: { anchor: linea.from }, effects: EditorView.scrollIntoView(linea.from, { y: "center" }) });
    v.focus();
  }, [irA]);

  return <div ref={contenedor} className="h-full min-h-[420px] overflow-hidden" />;
}
