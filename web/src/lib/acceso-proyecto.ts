import { ErrorApi } from "@/lib/api";

// SP5-A17.2 (cierra H6): antes de mostrar los controles de un proyecto se comprueba que sea de
// la cuenta. La API responde 404 igual si el proyecto no existe o es de otra cuenta (RN-05),
// así que la pantalla no puede ni debe distinguirlos.
export type AccesoProyecto =
  | { tipo: "verificando" }
  | { tipo: "propio" }
  | { tipo: "ajeno" }
  | { tipo: "error"; mensaje: string };

export const MENSAJE_PROYECTO_AJENO = "Este proyecto no existe o no es tuyo.";

/** Traduce el error de una ruta protegida por `proyecto_propio` a un estado de acceso. */
export function accesoDesdeError(error: unknown): AccesoProyecto {
  if (error instanceof ErrorApi && error.status === 404) {
    return { tipo: "ajeno" };
  }
  return {
    tipo: "error",
    mensaje: error instanceof Error ? error.message : "No se pudo comprobar el proyecto.",
  };
}
