import { apiJson, ErrorApi } from "@/lib/api";
import { esperarServidor } from "@/lib/servidor-dormido";

// Reglas de negocio que se entienden (SP6-A21, RF-32): cada elemento que el usuario revisó y
// guardó a partir de su contexto, con su texto completo y la frase de la que salió. La API los
// lee de Supabase (GET /proyectos/{id}/contexto/elementos, tabla elementos_contexto).

export type TipoElemento = "regla_negocio" | "requerimiento" | "caso_de_uso";

export interface ElementoContexto {
  id: string;
  tipo: TipoElemento;
  texto: string;
  frase_origen: string;
}

export interface ElementosGuardados {
  elementos: ElementoContexto[];
  actualizado_en: string | null;
}

export type EstadoReglas =
  | { tipo: "cargando" }
  | { tipo: "ajeno" }
  | { tipo: "error"; mensaje: string }
  | { tipo: "listo"; datos: ElementosGuardados };

const ETIQUETAS: Record<TipoElemento, { una: string; varias: string }> = {
  regla_negocio: { una: "regla", varias: "reglas" },
  requerimiento: { una: "requerimiento", varias: "requerimientos" },
  caso_de_uso: { una: "caso de uso", varias: "casos de uso" },
};

/** La etiqueta del tipo, como en el diseño: «Regla de negocio», «Requerimiento», «Caso de uso». */
export function etiquetaTipo(tipo: TipoElemento): string {
  if (tipo === "regla_negocio") return "Regla de negocio";
  if (tipo === "requerimiento") return "Requerimiento";
  return "Caso de uso";
}

/** «4 reglas y 1 requerimiento», en el orden regla, requerimiento, caso de uso; sin los tipos en 0. */
export function resumenConteo(elementos: ElementoContexto[]): string {
  const partes = (Object.keys(ETIQUETAS) as TipoElemento[])
    .map((tipo) => {
      const n = elementos.filter((e) => e.tipo === tipo).length;
      if (n === 0) return null;
      return `${n} ${n === 1 ? ETIQUETAS[tipo].una : ETIQUETAS[tipo].varias}`;
    })
    .filter((parte): parte is string => parte !== null);
  if (partes.length <= 1) return partes[0] ?? "";
  return `${partes.slice(0, -1).join(", ")} y ${partes[partes.length - 1]}`;
}

/** «26 oct 2026», o null si la fecha no se puede leer. */
export function fechaCorta(iso: string | null): string | null {
  if (!iso) return null;
  const fecha = new Date(iso);
  if (Number.isNaN(fecha.getTime())) return null;
  return fecha
    .toLocaleDateString("es-MX", { day: "numeric", month: "short", year: "numeric" })
    .replace(/\./g, "")
    .replace(/ de /g, " ");
}

/** Traduce un error de la API: 404 es un proyecto ajeno o inexistente (RN-05), lo demás se dice. */
export function estadoDesdeError(error: unknown): EstadoReglas {
  if (error instanceof ErrorApi && error.status === 404) return { tipo: "ajeno" };
  return {
    tipo: "error",
    mensaje: error instanceof Error ? error.message : "No se pudieron leer las reglas.",
  };
}

/**
 * S042-P3 (l): con la API dormida, a los 5 s se llama `alTardar` y a los 90 s se deja de esperar.
 */
export async function leerReglas(
  proyectoId: string,
  opciones: { alTardar?: () => void } = {},
): Promise<EstadoReglas> {
  try {
    const datos = (await esperarServidor(
      (signal) =>
        apiJson(`/proyectos/${encodeURIComponent(proyectoId)}/contexto/elementos`, { signal }),
      opciones,
    )) as ElementosGuardados;
    return {
      tipo: "listo",
      datos: {
        elementos: Array.isArray(datos?.elementos) ? datos.elementos : [],
        actualizado_en: datos?.actualizado_en ?? null,
      },
    };
  } catch (error) {
    return estadoDesdeError(error);
  }
}
