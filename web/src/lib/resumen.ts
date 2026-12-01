import { apiJson, ErrorApi } from '@/lib/api';
import { limpiarMojibake } from '@/lib/alternativas';
import { resolverEstadoError, type EstadoErrorResuelto } from '@/lib/estado-api';
import type { Hallazgo } from '@/lib/tipos-hallazgo';

export type PrioridadResumen = {
  hallazgo_id: string;
  razon: string;
};

export type ResumenDiagnostico = {
  resumen: string;
  prioridad: PrioridadResumen[];
  modelo: string;
  version: string;
  tokens: Record<string, unknown> | number;
};

export type ResultadoResumen =
  | { ok: true; resumen: ResumenDiagnostico }
  | { ok: false; status: number | null; detail: string; estadoError: EstadoErrorResuelto };

const MENSAJE_RESPUESTA_INVALIDA = 'La API devolvió una respuesta de resumen no válida.';

export function parsearResumen(valor: unknown): ResumenDiagnostico | null {
  if (typeof valor !== 'object' || valor === null) return null;
  const objeto = valor as Record<string, unknown>;
  const prioridad = objeto.prioridad;
  const tokens = objeto.tokens;

  if (
    typeof objeto.resumen !== 'string' ||
    !objeto.resumen.trim() ||
    typeof objeto.modelo !== 'string' ||
    !objeto.modelo.trim() ||
    typeof objeto.version !== 'string' ||
    !objeto.version.trim() ||
    !Array.isArray(prioridad) ||
    (typeof tokens !== 'number' && (typeof tokens !== 'object' || tokens === null || Array.isArray(tokens)))
  ) {
    return null;
  }

  const elementos = prioridad.filter(
    (item): item is PrioridadResumen =>
      typeof item === 'object' &&
      item !== null &&
      typeof (item as Record<string, unknown>).hallazgo_id === 'string' &&
      Boolean((item as Record<string, unknown>).hallazgo_id) &&
      typeof (item as Record<string, unknown>).razon === 'string' &&
      Boolean((item as Record<string, unknown>).razon),
  );

  if (elementos.length !== prioridad.length) return null;
  return {
    resumen: limpiarMojibake(objeto.resumen),
    prioridad: elementos.map((e) => ({
      hallazgo_id: e.hallazgo_id,
      razon: limpiarMojibake(e.razon),
    })),
    modelo: objeto.modelo,
    version: objeto.version,
    tokens: tokens as Record<string, unknown> | number,
  };
}

export function prioridadesExistentes(
  resumen: ResumenDiagnostico,
  hallazgos: Hallazgo[],
) {
  const porId = new Map(hallazgos.map((hallazgo) => [hallazgo.id, hallazgo]));
  return resumen.prioridad.flatMap((prioridad) => {
    const hallazgo = porId.get(prioridad.hallazgo_id);
    return hallazgo ? [{ prioridad, hallazgo }] : [];
  });
}

export async function solicitarResumen(
  proyectoId: string,
  analisisId: string,
): Promise<ResultadoResumen> {
  try {
    const respuesta = await apiJson(
      `/proyectos/${encodeURIComponent(proyectoId)}/analisis/${encodeURIComponent(analisisId)}/resumen`,
      { method: 'POST' },
    );
    const resumen = parsearResumen(respuesta);
    return resumen
      ? { ok: true, resumen }
      : {
          ok: false,
          status: null,
          detail: MENSAJE_RESPUESTA_INVALIDA,
          estadoError: resolverEstadoError({
            status: null,
            codigo: "error_interno",
            mensaje: MENSAJE_RESPUESTA_INVALIDA,
          }),
        };
  } catch (error) {
    if (error instanceof ErrorApi) {
      return {
        ok: false,
        status: error.status,
        detail: error.message,
        estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
      };
    }
    const estadoError = resolverEstadoError(error, { codigo403: "sin_aceptacion" });
    return {
      ok: false,
      status: null,
      detail: error instanceof Error ? error.message : MENSAJE_RESPUESTA_INVALIDA,
      estadoError,
    };
  }
}
