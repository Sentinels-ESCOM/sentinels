import { EditorState, type Extension } from "@codemirror/state";
import { EditorView } from "@codemirror/view";

/**
 * Lo que vuelve de solo lectura al visor de una versión anterior (SP9-A20.2): `readOnly` impide
 * cualquier edición del documento y `editable: false` quita el área editable (sin cursor ni teclado).
 * Vive aparte del componente para poder probarlo sin pantalla.
 */
export function extensionesSoloLectura(): Extension[] {
  return [EditorState.readOnly.of(true), EditorView.editable.of(false)];
}
