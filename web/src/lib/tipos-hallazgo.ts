export type Hallazgo = {
  id: string;
  archivo: string;
  linea: number;
  regla: string;
  rf: string;
  /** Tipo de problema (contrato v0.4; optimización desde v0.7). Opcional: GET …/analisis/ultimo todavía no lo devuelve. */
  eje?:
    | "buenas prácticas"
    | "buenas_prácticas"
    | "seguridad"
    | "optimización"
    | "optimizacion"
    | "Optimización";
  severidad: "crítica" | "alta" | "media" | "baja";
  mensaje: string;
  instrumento: {
    nombre: "ruff" | "regla propia";
    version: string;
  };
  estado: "detectado por regla";
  version_motor: string;
};
