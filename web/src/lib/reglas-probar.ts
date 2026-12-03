import { apiFetch } from "@/lib/api";
import { textoSinCuota } from "@/lib/cuota-ia";

export interface CoincidenciaRegla {
  archivo: string;
  linea: number;
  razon: string;
}

export interface RespuestaReglaExitosa {
  ok: true;
  coincidencias: CoincidenciaRegla[];
  modelo: string;
  version: string;
  tokens: number | Record<string, number>;
  archivos_revisados?: number;
  archivos_omitidos?: number;
}

export type TipoErrorRegla =
  | "sin-aceptacion"
  | "cuota-agotada"
  | "servicio-ia"
  | "red"
  | "no-procesable"
  | "no-encontrado"
  | "desconocido";

/** S043-P8: cuando la API dice que la respuesta de la IA no se pudo validar, la IA SÍ contestó:
 *  el título no puede decir «no respondió». */
export const TITULO_RESPUESTA_NO_USABLE = "La IA contestó algo que no se pudo usar";

/** ¿El cuerpo del 503 habla de una respuesta que llegó pero no se pudo validar/usar? */
export function esRespuestaNoUsable(detalle: string | null | undefined): boolean {
  return typeof detalle === "string" && /no se pudo validar|se descart[oó]/i.test(detalle);
}

export interface RespuestaReglaError {
  ok: false;
  status: number | null;
  tipo: TipoErrorRegla;
  codigo: string;
  titulo: string;
  texto: string;
  boton?: string;
}

export type ResultadoProbarRegla = RespuestaReglaExitosa | RespuestaReglaError;

const MENSAJE_ERROR_RED =
  "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";

export const ESTADOS_DISEÑO = {
  "403": {
    codigo: "403",
    titulo: "Falta aceptar el envío a la IA",
    texto:
      "Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.",
    boton: "Revisar y aceptar",
  },
  "429": {
    codigo: "429",
    titulo: "Ya usaste tus consultas de hoy",
    // Sin número: el límite real lo pone la pantalla cuando lo conoce (S042-P3, T09.7).
    texto: textoSinCuota(),
    boton: undefined,
  },
  "503": {
    codigo: "503",
    titulo: "El servicio de IA no respondió",
    texto:
      "El proveedor del modelo no contestó. Inténtalo de nuevo en unos minutos; lo que detectó el motor sigue disponible.",
    boton: "Reintentar",
  },
  red: {
    codigo: "red",
    titulo: "No se pudo conectar con la API",
    texto:
      "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
    boton: "Reintentar",
  },
  "0": {
    codigo: "0",
    titulo: "Sin coincidencias",
    texto:
      "La IA no encontró lugares donde la regla deje de cumplirse. Eso no prueba que se cumpla en todo el proyecto: revisa los archivos que más importan.",
    boton: undefined,
  },
} as const;

function extraerDetalle(payload: unknown): string | null {
  if (typeof payload === "object" && payload !== null) {
    const obj = payload as Record<string, unknown>;
    if (typeof obj.mensaje === "string" && obj.mensaje.trim()) {
      return obj.mensaje.trim();
    }
    if (typeof obj.detail === "string" && obj.detail.trim()) {
      return obj.detail.trim();
    }
    if (typeof obj.detail === "object" && obj.detail !== null) {
      const d = obj.detail as Record<string, unknown>;
      if (typeof d.mensaje === "string" && d.mensaje.trim()) {
        return d.mensaje.trim();
      }
    }
  }
  return null;
}

function extraerCodigo(payload: unknown): string | null {
  if (typeof payload === "object" && payload !== null) {
    const obj = payload as Record<string, unknown>;
    if (typeof obj.codigo === "string" && obj.codigo.trim()) {
      return obj.codigo.trim();
    }
    if (typeof obj.detail === "object" && obj.detail !== null) {
      const d = obj.detail as Record<string, unknown>;
      if (typeof d.codigo === "string" && d.codigo.trim()) {
        return d.codigo.trim();
      }
    }
  }
  return null;
}

function esErrorDeRed(error: unknown): boolean {
  if (error instanceof TypeError) return true;
  if (
    error instanceof Error &&
    /failed to fetch|networkerror|load failed|connection refused/i.test(error.message)
  ) {
    return true;
  }
  return false;
}

export function formatearTokens(tokens: number | Record<string, number>): string {
  if (typeof tokens === "number") {
    return `${tokens.toLocaleString("es-MX")} tokens`;
  }
  if (typeof tokens === "object" && tokens !== null) {
    const total =
      typeof tokens.total === "number"
        ? tokens.total
        : Object.values(tokens).reduce((acc, v) => (typeof v === "number" ? acc + v : acc), 0);
    return `${total.toLocaleString("es-MX")} tokens`;
  }
  return "";
}

/**
 * Envía una regla ad-hoc al endpoint `POST /proyectos/{id}/reglas/probar` (SP6-A18, SP6-A25).
 * Cumple con el diseño de Luis (`Reglas-negocio.dc.html`, `Estados.dc.html`) y el contrato OpenAPI v0.6.
 */
export async function probarReglaEnProyecto(
  proyectoId: string,
  regla: string
): Promise<ResultadoProbarRegla> {
  const reglaLimpia = regla.trim();
  if (!reglaLimpia) {
    return {
      ok: false,
      status: 422,
      tipo: "no-procesable",
      codigo: "422",
      titulo: "Regla no válida",
      texto: "La regla no puede estar vacía.",
    };
  }

  if (reglaLimpia.length > 300) {
    return {
      ok: false,
      status: 422,
      tipo: "no-procesable",
      codigo: "422",
      titulo: "Regla no válida",
      texto: "La regla no puede exceder los 300 caracteres.",
    };
  }

  try {
    const respuesta = await apiFetch(
      `/proyectos/${encodeURIComponent(proyectoId)}/reglas/probar`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ regla: reglaLimpia }),
      }
    );

    let payload: unknown = null;
    try {
      payload = await respuesta.json();
    } catch {
      payload = null;
    }

    if (!respuesta.ok) {
      const detalle = extraerDetalle(payload);
      const codigoResp = extraerCodigo(payload);

      if (respuesta.status === 403) {
        return {
          ok: false,
          status: 403,
          tipo: "sin-aceptacion",
          codigo: codigoResp || ESTADOS_DISEÑO["403"].codigo,
          titulo: ESTADOS_DISEÑO["403"].titulo,
          texto: detalle || ESTADOS_DISEÑO["403"].texto,
          boton: ESTADOS_DISEÑO["403"].boton,
        };
      }

      if (respuesta.status === 429) {
        return {
          ok: false,
          status: 429,
          tipo: "cuota-agotada",
          codigo: codigoResp || ESTADOS_DISEÑO["429"].codigo,
          titulo: ESTADOS_DISEÑO["429"].titulo,
          texto: detalle || ESTADOS_DISEÑO["429"].texto,
        };
      }

      if (respuesta.status === 503) {
        return {
          ok: false,
          status: 503,
          tipo: "servicio-ia",
          codigo: codigoResp || ESTADOS_DISEÑO["503"].codigo,
          titulo: esRespuestaNoUsable(detalle) ? TITULO_RESPUESTA_NO_USABLE : ESTADOS_DISEÑO["503"].titulo,
          texto: detalle || ESTADOS_DISEÑO["503"].texto,
          boton: ESTADOS_DISEÑO["503"].boton,
        };
      }

      if (respuesta.status === 422) {
        return {
          ok: false,
          status: 422,
          tipo: "no-procesable",
          codigo: codigoResp || "422",
          titulo: "No fue posible probar la regla",
          texto: detalle || "El proyecto no contiene archivos analizables o la regla no es válida.",
        };
      }

      if (respuesta.status === 404) {
        return {
          ok: false,
          status: 404,
          tipo: "no-encontrado",
          codigo: codigoResp || "404",
          titulo: "Proyecto no encontrado",
          texto: detalle || "El proyecto solicitado no existe o no tienes acceso a él.",
        };
      }

      return {
        ok: false,
        status: respuesta.status,
        tipo: "desconocido",
        codigo: codigoResp || String(respuesta.status),
        titulo: "Error al probar la regla",
        texto: detalle || `La API respondió con el estado ${respuesta.status}.`,
      };
    }

    if (typeof payload !== "object" || payload === null) {
      return {
        ok: false,
        status: respuesta.status,
        tipo: "desconocido",
        codigo: "500",
        titulo: "Respuesta no válida",
        texto: "La API devolvió un formato no válido.",
      };
    }

    const datos = payload as Record<string, unknown>;
    const coincidenciasRaw = Array.isArray(datos.coincidencias) ? datos.coincidencias : [];
    const coincidencias: CoincidenciaRegla[] = coincidenciasRaw
      .filter((item): item is Record<string, unknown> => typeof item === "object" && item !== null)
      .map((item) => ({
        archivo: typeof item.archivo === "string" ? item.archivo : "",
        linea: typeof item.linea === "number" ? item.linea : 1,
        razon: typeof item.razon === "string" ? item.razon : "",
      }));

    return {
      ok: true,
      coincidencias,
      modelo: typeof datos.modelo === "string" ? datos.modelo : "modelo-ia",
      version: typeof datos.version === "string" ? datos.version : "1.0",
      tokens:
        typeof datos.tokens === "number" || (typeof datos.tokens === "object" && datos.tokens !== null)
          ? (datos.tokens as number | Record<string, number>)
          : 0,
      archivos_revisados:
        typeof datos.archivos_revisados === "number" ? datos.archivos_revisados : undefined,
      archivos_omitidos:
        typeof datos.archivos_omitidos === "number" ? datos.archivos_omitidos : undefined,
    };
  } catch (error) {
    if (esErrorDeRed(error)) {
      return {
        ok: false,
        status: null,
        tipo: "red",
        codigo: ESTADOS_DISEÑO.red.codigo,
        titulo: ESTADOS_DISEÑO.red.titulo,
        texto: ESTADOS_DISEÑO.red.texto,
        boton: ESTADOS_DISEÑO.red.boton,
      };
    }

    return {
      ok: false,
      status: null,
      tipo: "desconocido",
      codigo: "error",
      titulo: "Error de conexión",
      texto: error instanceof Error ? error.message : MENSAJE_ERROR_RED,
      boton: "Reintentar",
    };
  }
}
