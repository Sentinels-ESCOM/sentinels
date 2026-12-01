import { apiFetch } from "@/lib/api";
import { limpiarMojibake } from "@/lib/alternativas";
import { resolverEstadoError, type EstadoErrorResuelto } from "@/lib/estado-api";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

export type ResultadoExplicacion =
  | {
      ok: true;
      explicacion: {
        texto: string;
        modelo: string;
        version: string;
      };
    }
  | {
      ok: false;
      status: number | null;
      detail: string;
      estadoError: EstadoErrorResuelto;
    };

const MENSAJE_ERROR_RED =
  "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";

function esObjeto(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null;
}

function detailDeError(payload: unknown, status: number): string {
  if (esObjeto(payload)) {
    if (typeof payload.mensaje === "string" && payload.mensaje.trim()) {
      return payload.mensaje.trim();
    }
    if (typeof payload.detail === "string" && payload.detail.trim()) {
      return payload.detail.trim();
    }
    if (esObjeto(payload.detail) && typeof payload.detail.mensaje === "string" && payload.detail.mensaje.trim()) {
      return payload.detail.mensaje.trim();
    }
  }
  return `La API respondió con el estado ${status}.`;
}

function mensajeDeRed(error: unknown): string | null {
  if (error instanceof TypeError) return MENSAJE_ERROR_RED;
  if (
    error instanceof Error &&
    /failed to fetch|networkerror|load failed/i.test(error.message)
  ) {
    return MENSAJE_ERROR_RED;
  }
  return null;
}

export async function solicitarExplicacion(
  proyectoId: string,
  hallazgo: Hallazgo,
): Promise<ResultadoExplicacion> {
  try {
    const respuesta = await apiFetch(
      `/proyectos/${encodeURIComponent(proyectoId)}/hallazgos/${encodeURIComponent(hallazgo.id)}/explicacion`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          archivo: hallazgo.archivo,
          linea: hallazgo.linea,
          regla: hallazgo.regla,
          severidad: hallazgo.severidad,
        }),
      },
    );

    let payload: unknown;
    try {
      payload = await respuesta.json();
    } catch (error) {
      if (!(error instanceof SyntaxError)) throw error;
      payload = null;
    }

    if (!respuesta.ok) {
      return {
        ok: false,
        status: respuesta.status,
        detail: detailDeError(payload, respuesta.status),
        estadoError: resolverEstadoError(
          { status: respuesta.status, payload },
          { codigo403: "sin_aceptacion" },
        ),
      };
    }

    if (!esObjeto(payload)) {
      return {
        ok: false,
        status: respuesta.status,
        detail: "La API devolvió una respuesta no válida.",
        estadoError: resolverEstadoError({
          status: respuesta.status,
          codigo: "error_interno",
          mensaje: "La API devolvió una respuesta no válida.",
        }),
      };
    }

    if (typeof payload.explicacion !== "string" || !payload.explicacion.trim()) {
      const advertencia = Array.isArray(payload.advertencias)
        ? payload.advertencias.find((item): item is string => typeof item === "string")
        : undefined;
      return {
        ok: false,
        status: respuesta.status,
        detail: advertencia ?? "La API no generó una explicación.",
        estadoError: resolverEstadoError({
          status: respuesta.status,
          codigo: "error_interno",
          mensaje: advertencia ?? "La API no generó una explicación.",
        }),
      };
    }

    if (
      typeof payload.modelo !== "string" ||
      typeof payload.version !== "string" ||
      payload.estado !== "sin validar"
    ) {
      return {
        ok: false,
        status: respuesta.status,
        detail: "La API devolvió una respuesta no válida.",
        estadoError: resolverEstadoError({
          status: respuesta.status,
          codigo: "error_interno",
          mensaje: "La API devolvió una respuesta no válida.",
        }),
      };
    }

    return {
      ok: true,
      explicacion: {
        texto: limpiarMojibake(payload.explicacion),
        modelo: payload.modelo,
        version: payload.version,
      },
    };
  } catch (error) {
    const mensajeRed = mensajeDeRed(error);
    if (mensajeRed) {
      return {
        ok: false,
        status: null,
        detail: mensajeRed,
        estadoError: resolverEstadoError({ status: null, mensaje: mensajeRed }),
      };
    }
    const estadoError = resolverEstadoError(error, { codigo403: "sin_aceptacion" });
    return {
      ok: false,
      status: null,
      detail:
        error instanceof Error
          ? error.message
          : "No fue posible solicitar la explicación.",
      estadoError,
    };
  }
}

/** RN-09: la aceptación vale para un proyecto; en otro se vuelve a pedir (SP7-A20.2). */
export const TEXTO_ACEPTACION_POR_PROYECTO =
  "La aceptación es por proyecto: la das una vez en este proyecto y en cada proyecto nuevo se vuelve a pedir.";

/**
 * Cuando la API niega la explicación porque falta la aceptación (RN-09, HTTP 403),
 * el usuario necesita un camino a la pantalla donde se acepta; para los demás
 * errores no hay nada que hacer en otra pantalla.
 */
export function enlaceParaResolver(
  status: number | null,
  proyectoId: string,
  origen?: string,
): { href: string; texto: string } | null {
  if (status !== 403) return null;
  const param = origen ? `?volver=${encodeURIComponent(origen)}` : "";
  return {
    href: `/proyectos/${encodeURIComponent(proyectoId)}/contexto${param}`,
    texto: "Ir a aceptar en este proyecto",
  };
}
