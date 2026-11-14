export type CodigoEstadoApi =
  | "sin_sesion"
  | "sin_permiso"
  | "no_encontrado"
  | "entrada_invalida"
  | "sin_aceptacion"
  | "sin_cuota"
  | "ia_no_responde"
  | "entorno_no_disponible"
  | "tiempo_agotado"
  | "error_interno";

export type CodigoEstadoResuelto = CodigoEstadoApi | "sin_respuesta" | (string & {});

export type EstadoErrorResuelto = {
  codigo: CodigoEstadoResuelto;
  mensajeRespaldo: string | null;
};

function esObjeto(valor: unknown): valor is Record<string, unknown> {
  return typeof valor === "object" && valor !== null && !Array.isArray(valor);
}

function textoApi(valor: unknown): string | null {
  if (typeof valor === "string" && valor.trim()) return valor.trim();
  if (esObjeto(valor) && "motivo" in valor) return textoApi(valor.motivo);
  return null;
}

function mensajeDe(payload: unknown, fuente: unknown): string | null {
  if (esObjeto(payload)) {
    const mensaje = textoApi(payload.mensaje) ?? textoApi(payload.detail);
    if (mensaje) return mensaje;
  }
  if (esObjeto(fuente)) {
    const mensaje = textoApi(fuente.mensaje) ?? textoApi(fuente.detail) ??
      (esObjeto(fuente.payload) ? textoApi(fuente.payload.mensaje) ?? textoApi(fuente.payload.detail) : null);
    if (mensaje) return mensaje;
  }
  if (fuente instanceof Error && !fuente.message.startsWith("La API respondió con el estado ")) {
    return textoApi(fuente.message);
  }
  return null;
}

function codigoExplicito(payload: unknown, fuente: unknown): string | null {
  if (esObjeto(payload) && typeof payload.codigo === "string" && payload.codigo.trim()) {
    return payload.codigo.trim();
  }
  if (esObjeto(fuente) && typeof fuente.codigo === "string" && fuente.codigo.trim()) {
    return fuente.codigo.trim();
  }
  if (esObjeto(fuente) && esObjeto(fuente.payload) &&
    typeof fuente.payload.codigo === "string" && fuente.payload.codigo.trim()) {
    return fuente.payload.codigo.trim();
  }
  return null;
}

function statusHttp(fuente: unknown): number | null {
  if (esObjeto(fuente) && typeof fuente.status === "number") return fuente.status;
  return null;
}

function payloadDe(fuente: unknown): unknown {
  return esObjeto(fuente) && "payload" in fuente ? fuente.payload : fuente;
}

/**
 * Normaliza los errores HTTP mientras develop aún usa el contrato anterior.
 * TODO provisional: eliminar las inferencias por HTTP cuando el contrato v0.8 esté integrado en develop.
 */
export function resolverEstadoError(
  fuente: unknown,
  opciones: { codigo403?: "sin_aceptacion" | "sin_permiso" } = {},
): EstadoErrorResuelto {
  const payload = payloadDe(fuente);
  const mensajeRespaldo = mensajeDe(payload, fuente);
  const codigo = codigoExplicito(payload, fuente);
  if (codigo) return { codigo, mensajeRespaldo };

  const status = statusHttp(fuente);
  if (status === null || fuente instanceof TypeError) {
    return { codigo: "sin_respuesta", mensajeRespaldo };
  }
  if (status === 429) return { codigo: "sin_cuota", mensajeRespaldo };
  if (status === 503) return { codigo: "error_interno", mensajeRespaldo };
  if (status === 401) return { codigo: "sin_sesion", mensajeRespaldo };
  if (status === 403) return { codigo: opciones.codigo403 ?? "sin_permiso", mensajeRespaldo };
  if (status === 404) return { codigo: "no_encontrado", mensajeRespaldo };
  if (status === 422) return { codigo: "entrada_invalida", mensajeRespaldo };
  if (status === 408 || status === 504) return { codigo: "tiempo_agotado", mensajeRespaldo };
  return { codigo: "error_interno", mensajeRespaldo };
}
