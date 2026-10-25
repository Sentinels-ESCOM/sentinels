import { apiJson, ErrorApi } from "@/lib/api";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

export type EstadoCorreccion = "sin validar" | "sin corrección";

export type CriterioVeredicto = {
  nombre: string;
  cumple: boolean;
  detalle: string;
};

export type VeredictoCorreccion = {
  cumple: boolean;
  resumen: string;
  criterios: CriterioVeredicto[];
};

export type CorreccionPropuesta = {
  diff: string | null;
  modelo: string;
  version: string;
  tokens: Record<string, unknown>;
  estado: EstadoCorreccion;
  veredicto: VeredictoCorreccion;
};

export type ResultadoCorreccion =
  | { ok: true; correccion: CorreccionPropuesta }
  | { ok: false; status: number | null; detail: string };

const MENSAJE_NO_DISPONIBLE = "La propuesta de corrección aún no está disponible";
const MENSAJE_ERROR_RED =
  "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";

const ESTADOS: EstadoCorreccion[] = ["sin validar", "sin corrección"];

function esObjeto(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null && !Array.isArray(valor);
}

function textoNoVacio(valor: unknown): valor is string {
  return typeof valor === "string" && valor.trim().length > 0;
}

function parsearVeredicto(valor: unknown): VeredictoCorreccion | null {
  if (
    !esObjeto(valor) ||
    typeof valor.cumple !== "boolean" ||
    !textoNoVacio(valor.resumen) ||
    !Array.isArray(valor.criterios)
  ) {
    return null;
  }

  const criterios: CriterioVeredicto[] = [];
  for (const criterio of valor.criterios) {
    if (
      !esObjeto(criterio) ||
      !textoNoVacio(criterio.nombre) ||
      typeof criterio.cumple !== "boolean" ||
      typeof criterio.detalle !== "string"
    ) {
      return null;
    }
    criterios.push({
      nombre: criterio.nombre,
      cumple: criterio.cumple,
      detalle: criterio.detalle,
    });
  }

  return {
    cumple: valor.cumple,
    resumen: valor.resumen,
    criterios,
  };
}

export function parsearCorreccion(valor: unknown): CorreccionPropuesta | null {
  if (
    !esObjeto(valor) ||
    !(valor.diff === null || (typeof valor.diff === "string" && valor.diff.trim().length > 0)) ||
    !textoNoVacio(valor.modelo) ||
    !textoNoVacio(valor.version) ||
    !esObjeto(valor.tokens) ||
    typeof valor.estado !== "string" ||
    !ESTADOS.includes(valor.estado as EstadoCorreccion)
  ) {
    return null;
  }

  const veredicto = parsearVeredicto(valor.veredicto);
  if (!veredicto) return null;

  return {
    diff: valor.diff,
    modelo: valor.modelo,
    version: valor.version,
    tokens: valor.tokens,
    estado: valor.estado as EstadoCorreccion,
    veredicto,
  };
}

export function etiquetaVeredicto(correccion: CorreccionPropuesta): string {
  if (!correccion.veredicto.cumple) {
    return "sin validar";
  }
  if (correccion.diff !== null) return correccion.veredicto.resumen;
  return correccion.estado;
}

export function resultadoErrorCorreccion(error: unknown): Extract<ResultadoCorreccion, { ok: false }> {
  if (error instanceof ErrorApi) {
    if (error.status === 404) {
      return { ok: false, status: 404, detail: MENSAJE_NO_DISPONIBLE };
    }
    if (error.status === null) {
      return { ok: false, status: null, detail: MENSAJE_ERROR_RED };
    }
    return { ok: false, status: error.status, detail: error.message };
  }

  return {
    ok: false,
    status: null,
    detail: error instanceof Error ? error.message : "No se pudo proponer la corrección.",
  };
}

export async function solicitarCorreccion(
  proyectoId: string,
  hallazgo: Hallazgo,
): Promise<ResultadoCorreccion> {
  const ruta =
    `/proyectos/${encodeURIComponent(proyectoId)}` +
    `/hallazgos/${encodeURIComponent(hallazgo.id)}/correccion`;

  try {
    const payload = await apiJson(ruta, {
      method: "POST",
      body: JSON.stringify({
        archivo: hallazgo.archivo,
        linea: hallazgo.linea,
        regla: hallazgo.regla,
        severidad: hallazgo.severidad,
      }),
    });
    const correccion = parsearCorreccion(payload);
    if (!correccion) {
      return {
        ok: false,
        status: null,
        detail: "La API devolvió una respuesta de corrección no válida.",
      };
    }
    return { ok: true, correccion };
  } catch (error) {
    return resultadoErrorCorreccion(error);
  }
}
