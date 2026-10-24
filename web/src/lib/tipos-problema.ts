import type { Hallazgo } from "@/lib/tipos-hallazgo";

// Tipo de problema de un hallazgo (SP5-A05, RF-25): buenas prácticas (RF-07 a RF-12) o seguridad
// (RF-13 a RF-16). La API todavía no devuelve `eje` en GET …/analisis/ultimo, así que se deduce del
// `rf`; si `eje` llega, manda él. El esquema admite «buenas prácticas» y «buenas_prácticas».

export type TipoProblema = "buenas-practicas" | "seguridad";

export const TIPOS_PROBLEMA: TipoProblema[] = ["buenas-practicas", "seguridad"];

export const ETIQUETA_TIPO: Record<TipoProblema, string> = {
  "buenas-practicas": "Buenas prácticas",
  seguridad: "Seguridad",
};

/** Nombre corto de cada RF (requerimientos del Sprint 1); lo comparte el catálogo de SP5-A33.2. */
export const NOMBRE_RF: Record<string, string> = {
  "RF-07": "Nombres PEP 8",
  "RF-08": "Docstrings faltantes",
  "RF-09": "Formato",
  "RF-10": "Complejidad excesiva",
  "RF-11": "Código muerto y duplicado",
  "RF-12": "Manejo de errores deficiente",
  "RF-13": "Inyección de código",
  "RF-14": "Inyección SQL",
  "RF-15": "Secretos en el código",
  "RF-16": "Deserialización y funciones inseguras",
};

function numeroRf(rf: string): number | null {
  const m = /^RF-(\d{2})$/.exec(rf);
  return m ? Number(m[1]) : null;
}

/** Tipo de problema del hallazgo: el `eje` de la API si viene, si no el que corresponde a su RF. */
export function tipoDe(h: Pick<Hallazgo, "rf" | "eje">): TipoProblema {
  if (h.eje === "seguridad") return "seguridad";
  if (h.eje === "buenas prácticas" || h.eje === "buenas_prácticas") return "buenas-practicas";
  const n = numeroRf(h.rf);
  return n !== null && n >= 13 && n <= 16 ? "seguridad" : "buenas-practicas";
}

/** «RF-14 Inyección SQL»; si el RF no está en la tabla, solo su id. */
export function nombreRf(rf: string): string {
  return NOMBRE_RF[rf] ? `${rf} ${NOMBRE_RF[rf]}` : rf;
}

export type ConteoTipo = {
  tipo: TipoProblema;
  total: number;
  porRf: { rf: string; total: number }[];
};

/**
 * Conteo por tipo y por RF calculado sobre la misma lista que se muestra: así los números
 * siempre coinciden con los renglones (RF-25). Los dos tipos aparecen aunque tengan 0.
 */
export function contarPorTipo(hallazgos: Pick<Hallazgo, "rf" | "eje">[]): ConteoTipo[] {
  return TIPOS_PROBLEMA.map((tipo) => {
    const delTipo = hallazgos.filter((h) => tipoDe(h) === tipo);
    const porRf = new Map<string, number>();
    for (const h of delTipo) porRf.set(h.rf, (porRf.get(h.rf) ?? 0) + 1);
    return {
      tipo,
      total: delTipo.length,
      porRf: [...porRf.entries()]
        .map(([rf, total]) => ({ rf, total }))
        .sort((a, b) => a.rf.localeCompare(b.rf)),
    };
  });
}
