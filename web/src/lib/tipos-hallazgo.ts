export type Hallazgo = {
  id: string;
  archivo: string;
  linea: number;
  regla: string;
  rf: string;
  severidad: "crítica" | "alta" | "media" | "baja";
  mensaje: string;
  instrumento: {
    nombre: "ruff" | "regla propia";
    version: string;
  };
  estado: "detectado por regla";
  version_motor: string;
};
