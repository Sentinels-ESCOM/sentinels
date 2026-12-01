import { apiJson, ErrorApi } from "@/lib/api";
import { ESTADOS_DISEÑO } from "@/lib/reglas-probar";
import { resolverEstadoError, type EstadoErrorResuelto } from "@/lib/estado-api";
import { parsearTiempos, type TiemposAlternativa } from "@/lib/tiempos";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

export type CriterioAlternativa = {
  nombre: string;
  cumple: boolean;
  detalle: string;
};

export type VeredictoAlternativa = {
  cumple: boolean;
  resumen?: string;
  criterios?: CriterioAlternativa[];
};

export type ExplicacionAlternativa = {
  que_cambia: string;
  por_que_resuelve: string;
  que_conserva: string;
};

export type ValidacionAlternativa = {
  estado: "conserva" | "rompe" | "no se pudo validar";
  pasan_original: number;
  pasan_corregido: number;
  total: number;
  rotas: string[];
  motivo: string | null;
};

export type Alternativa = {
  id: string;
  diff: string;
  explicacion: ExplicacionAlternativa;
  veredicto: VeredictoAlternativa;
  validacion: ValidacionAlternativa;
  lineas_cambiadas: number;
  recomendada: boolean;
  /** RF-20 (contrato v0.8): solo en alternativas de optimización; `null` si no aplica o no cumple el contrato. */
  tiempos?: TiemposAlternativa | null;
};

export type PruebasAlternativas = {
  origen: "proyecto" | "ia";
  archivo: string | null;
} | null;

export type RespuestaAlternativas = {
  alternativas: Alternativa[];
  razon_una_sola: string | null;
  pruebas: PruebasAlternativas;
  modelo: string;
  version: string;
  tokens: Record<string, unknown> | number;
};

export type ResultadoAlternativas =
  | { ok: true; alternativas: RespuestaAlternativas }
  | {
      ok: false;
      status: number | null;
      tipo: "sin-aceptacion" | "cuota-agotada" | "servicio-ia" | "red" | "desconocido";
      codigo: string;
      titulo: string;
      texto: string;
      estadoError: EstadoErrorResuelto;
      boton?: string;
    };

function esObjeto(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null && !Array.isArray(valor);
}

const PATRON_HEX_MOJIBAKE = /<([0-9A-Fa-f]{2})>/g;

export function limpiarMojibake(cadena: string): string {
  if (!cadena.includes("<")) return cadena;
  const conVacia = cadena.replace(/(vac)<FA>(a)/gi, "$1í$2");
  return conVacia.replace(PATRON_HEX_MOJIBAKE, (coincidencia, hex: string) => {
    const codigo = Number.parseInt(hex, 16);
    if (codigo === 0xfe || codigo === 0xfa) return "ó";
    if (codigo >= 0xa0 && codigo <= 0xff) return String.fromCharCode(codigo);
    return coincidencia;
  });
}

function textoNoVacio(valor: unknown): valor is string {
  return typeof valor === "string" && valor.trim().length > 0;
}

function enteroNoNegativo(valor: unknown): valor is number {
  return typeof valor === "number" && Number.isInteger(valor) && valor >= 0;
}

function parsearCriterios(valor: unknown): CriterioAlternativa[] | undefined | null {
  if (valor === undefined) return undefined;
  if (!Array.isArray(valor)) return null;
  const criterios: CriterioAlternativa[] = [];
  for (const criterio of valor) {
    if (
      !esObjeto(criterio) ||
      !textoNoVacio(criterio.nombre) ||
      typeof criterio.cumple !== "boolean" ||
      typeof criterio.detalle !== "string"
    ) {
      return null;
    }
    criterios.push({ nombre: criterio.nombre, cumple: criterio.cumple, detalle: criterio.detalle });
  }
  return criterios;
}

function parsearAlternativa(valor: unknown): Alternativa | null {
  if (!esObjeto(valor)) return null;
  const explicacion = valor.explicacion;
  const veredicto = valor.veredicto;
  const validacion = valor.validacion;
  if (
    !textoNoVacio(valor.id) ||
    !textoNoVacio(valor.diff) ||
    !esObjeto(explicacion) ||
    !textoNoVacio(explicacion.que_cambia) ||
    !textoNoVacio(explicacion.por_que_resuelve) ||
    !textoNoVacio(explicacion.que_conserva) ||
    !esObjeto(veredicto) ||
    typeof veredicto.cumple !== "boolean" ||
    (veredicto.resumen !== undefined && !textoNoVacio(veredicto.resumen)) ||
    !esObjeto(validacion) ||
    !["conserva", "rompe", "no se pudo validar"].includes(String(validacion.estado)) ||
    !enteroNoNegativo(validacion.pasan_original) ||
    !enteroNoNegativo(validacion.pasan_corregido) ||
    !enteroNoNegativo(validacion.total) ||
    !Array.isArray(validacion.rotas) ||
    !validacion.rotas.every((rota) => typeof rota === "string") ||
    (validacion.motivo !== null && typeof validacion.motivo !== "string") ||
    !enteroNoNegativo(valor.lineas_cambiadas) ||
    typeof valor.recomendada !== "boolean"
  ) {
    return null;
  }

  const criterios = parsearCriterios(veredicto.criterios);
  if (criterios === null) return null;

  return {
    id: valor.id,
    diff: valor.diff,
    explicacion: {
      que_cambia: limpiarMojibake(explicacion.que_cambia),
      por_que_resuelve: limpiarMojibake(explicacion.por_que_resuelve),
      que_conserva: limpiarMojibake(explicacion.que_conserva),
    },
    veredicto: {
      cumple: veredicto.cumple,
      ...(veredicto.resumen === undefined ? {} : { resumen: veredicto.resumen }),
      ...(criterios === undefined ? {} : { criterios }),
    },
    validacion: {
      estado: validacion.estado as ValidacionAlternativa["estado"],
      pasan_original: validacion.pasan_original,
      pasan_corregido: validacion.pasan_corregido,
      total: validacion.total,
      rotas: validacion.rotas,
      motivo: validacion.motivo,
    },
    lineas_cambiadas: valor.lineas_cambiadas,
    recomendada: valor.recomendada,
    ...tiemposDe(valor.tiempos),
  };
}

// Sin tiempos válidos la clave no se agrega: una respuesta v0.7 queda igual que antes.
function tiemposDe(valor: unknown): { tiempos?: TiemposAlternativa } {
  const tiempos = parsearTiempos(valor);
  return tiempos ? { tiempos } : {};
}

export function parsearAlternativas(valor: unknown): RespuestaAlternativas | null {
  if (!esObjeto(valor)) return null;
  if (
    !Array.isArray(valor.alternativas) ||
    valor.alternativas.length < 1 ||
    valor.alternativas.length > 3 ||
    !(valor.razon_una_sola === null || textoNoVacio(valor.razon_una_sola)) ||
    !(valor.pruebas === null || esObjeto(valor.pruebas)) ||
    !textoNoVacio(valor.modelo) ||
    !textoNoVacio(valor.version) ||
    !(typeof valor.tokens === "number" || esObjeto(valor.tokens))
  ) {
    return null;
  }

  const alternativas = valor.alternativas.map(parsearAlternativa);
  if (alternativas.some((alternativa) => alternativa === null)) return null;
  const alternativasValidas = alternativas as Alternativa[];
  if (new Set(alternativasValidas.map((alternativa) => alternativa.id)).size !== alternativasValidas.length) return null;
  if (alternativasValidas.filter((alternativa) => alternativa.recomendada).length > 1) return null;

  let pruebas: PruebasAlternativas = null;
  if (esObjeto(valor.pruebas)) {
    if (
      !["proyecto", "ia"].includes(String(valor.pruebas.origen)) ||
      (valor.pruebas.archivo !== null && typeof valor.pruebas.archivo !== "string")
    ) {
      return null;
    }
    pruebas = {
      origen: valor.pruebas.origen as "proyecto" | "ia",
      archivo: valor.pruebas.archivo,
    };
  }

  return {
    alternativas: alternativasValidas,
    razon_una_sola: valor.razon_una_sola === null ? null : limpiarMojibake(valor.razon_una_sola),
    pruebas,
    modelo: valor.modelo,
    version: valor.version,
    tokens: valor.tokens,
  };
}

function textoError(error: ErrorApi, predeterminado: string): string {
  return error.message.startsWith("La API respondió con el estado ") ? predeterminado : error.message;
}

export function resultadoErrorAlternativas(error: unknown): Extract<ResultadoAlternativas, { ok: false }> {
  if (error instanceof ErrorApi) {
    if (error.status === 403) {
      return {
        ok: false,
        status: 403,
        tipo: "sin-aceptacion",
        codigo: ESTADOS_DISEÑO["403"].codigo,
        titulo: ESTADOS_DISEÑO["403"].titulo,
        texto: textoError(error, ESTADOS_DISEÑO["403"].texto),
        estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
        boton: ESTADOS_DISEÑO["403"].boton,
      };
    }
    if (error.status === 429) {
      return {
        ok: false,
        status: 429,
        tipo: "cuota-agotada",
        codigo: ESTADOS_DISEÑO["429"].codigo,
        titulo: ESTADOS_DISEÑO["429"].titulo,
        texto: textoError(error, ESTADOS_DISEÑO["429"].texto),
        estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
      };
    }
    if (error.status === 503) {
      return {
        ok: false,
        status: 503,
        tipo: "servicio-ia",
        codigo: ESTADOS_DISEÑO["503"].codigo,
        titulo: ESTADOS_DISEÑO["503"].titulo,
        texto: textoError(error, ESTADOS_DISEÑO["503"].texto),
        estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
        boton: ESTADOS_DISEÑO["503"].boton,
      };
    }
    if (error.status === null) {
      return {
        ok: false,
        status: null,
        tipo: "red",
        codigo: ESTADOS_DISEÑO.red.codigo,
        titulo: ESTADOS_DISEÑO.red.titulo,
        texto: ESTADOS_DISEÑO.red.texto,
        estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
        boton: ESTADOS_DISEÑO.red.boton,
      };
    }
    return {
      ok: false,
      status: error.status,
      tipo: "desconocido",
      codigo: String(error.status),
      titulo: "Error al proponer alternativas",
      texto: error.message,
      estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
    };
  }

  return {
    ok: false,
    status: null,
    tipo: "red",
    codigo: ESTADOS_DISEÑO.red.codigo,
    titulo: ESTADOS_DISEÑO.red.titulo,
    texto: error instanceof Error ? error.message : ESTADOS_DISEÑO.red.texto,
    estadoError: resolverEstadoError(error, { codigo403: "sin_aceptacion" }),
    boton: ESTADOS_DISEÑO.red.boton,
  };
}

export async function solicitarAlternativas(
  proyectoId: string,
  hallazgo: Hallazgo,
): Promise<ResultadoAlternativas> {
  const ruta =
    `/proyectos/${encodeURIComponent(proyectoId)}` +
    `/hallazgos/${encodeURIComponent(hallazgo.id)}/alternativas`;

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
    const alternativas = parsearAlternativas(payload);
    if (!alternativas) {
      return {
        ok: false,
        status: null,
        tipo: "desconocido",
        codigo: "respuesta",
        titulo: "Respuesta no válida",
        texto: "La API devolvió una respuesta de alternativas no válida.",
        estadoError: resolverEstadoError({
          status: null,
          codigo: "error_interno",
          mensaje: "La API devolvió una respuesta de alternativas no válida.",
        }),
      };
    }
    return { ok: true, alternativas };
  } catch (error) {
    return resultadoErrorAlternativas(error);
  }
}
