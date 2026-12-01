import { apiJson } from "@/lib/api";

// S042-P3 (g, T05.3): el tablero avisa cuando el proyecto no tiene contexto de negocio.

export const AVISO_SIN_CONTEXTO =
  "Este proyecto no tiene contexto; el análisis se hizo solo con el código.";

/** ¿La respuesta de `GET /proyectos/{id}/contexto` dice que no hay contexto guardado? */
export function contextoVacio(datos: unknown): boolean {
  if (typeof datos !== "object" || datos === null) return false;
  const v = datos as { texto?: unknown; contexto?: unknown };
  const texto = typeof v.texto === "string" ? v.texto : typeof v.contexto === "string" ? v.contexto : null;
  return texto !== null && texto.trim() === "";
}

/**
 * true solo si la API confirma que el proyecto no tiene contexto. Si la consulta falla o responde
 * otra cosa, false: el aviso no se muestra y el tablero sigue igual.
 */
export async function proyectoSinContexto(proyectoId: string): Promise<boolean> {
  try {
    return contextoVacio(await apiJson(`/proyectos/${proyectoId}/contexto`));
  } catch {
    return false;
  }
}
