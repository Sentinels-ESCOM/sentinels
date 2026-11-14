import type { Hallazgo } from "@/lib/tipos-hallazgo";

// SP8-A17.2 (AC-S7-10): lo que devuelve el motor para el corpus de optimización de Mariana
// (api/tests/corpus/optimizacion/, los 5 archivos del zip analizados juntos), copiado de
// `analizar()` en develop 446ebf5 el 14-nov-2026. Va sin `eje`, como lo entrega hoy
// GET …/analisis/ultimo; el tipo se deduce del RF. Es la ENTRADA de la prueba; los esperados
// (4 de optimización, 0 en limpio.py) son los de Mariana y Francisco, escritos a mano.

type Fila = [archivo: string, linea: number, rf: string, regla: string, severidad: Hallazgo["severidad"]];

const FILAS: Fila[] = [
  ["limpio.py", 4, "RF-11", "codigo-muerto", "media"],
  ["limpio.py", 10, "RF-11", "codigo-muerto", "media"],
  ["rf18_append_bucle.py", 4, "RF-08", "D103", "baja"],
  ["rf18_append_bucle.py", 4, "RF-11", "codigo-muerto", "media"],
  ["rf18_append_bucle.py", 7, "RF-18", "append-a-comprension", "baja"],
  ["rf18_concatenacion_bucle.py", 4, "RF-08", "D103", "baja"],
  ["rf18_concatenacion_bucle.py", 4, "RF-11", "codigo-muerto", "media"],
  ["rf18_concatenacion_bucle.py", 7, "RF-18", "concatenacion-en-bucle", "baja"],
  ["rf18_in_lista_bucle.py", 4, "RF-08", "D103", "baja"],
  ["rf18_in_lista_bucle.py", 4, "RF-11", "codigo-muerto", "media"],
  ["rf18_in_lista_bucle.py", 7, "RF-18", "in-lista-en-bucle", "baja"],
  ["rf18_range_len.py", 4, "RF-08", "D103", "baja"],
  ["rf18_range_len.py", 4, "RF-11", "codigo-muerto", "media"],
  ["rf18_range_len.py", 6, "RF-18", "range-len", "baja"],
];

export const hallazgosCorpusOptimizacion: Hallazgo[] = FILAS.map(([archivo, linea, rf, regla, severidad], i) => ({
  id: `opt-${i + 1}`,
  archivo,
  linea,
  regla,
  rf,
  severidad,
  mensaje: `${regla} en ${archivo}:${linea}`,
  instrumento: { nombre: regla === "D103" ? "ruff" : "regla propia", version: "1.0" },
  estado: "detectado por regla",
  version_motor: "motor-1",
}));
