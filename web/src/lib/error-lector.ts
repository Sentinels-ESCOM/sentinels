/**
 * Lector de errores de la API (SP10-A17.1, PA-036.4).
 * Extrae de forma segura el mensaje legible de una respuesta de la API,
 * priorizando el formato estándar `{ codigo, mensaje }` (contrato v0.8 / api/app/errores.py)
 * y manteniendo compatibilidad con `detail` (FastAPI).
 * Nunca expone trazas, JSON crudo ni mensajes en inglés sin formatear.
 */

export function extraerMensajeError(
  payload: unknown,
  fallback = "Ocurrió un error inesperado."
): string {
  if (typeof payload === "object" && payload !== null) {
    const obj = payload as Record<string, unknown>;

    // 1. Prioridad: campo `mensaje` en el formato { codigo, mensaje }
    if (typeof obj.mensaje === "string" && obj.mensaje.trim()) {
      return obj.mensaje.trim();
    }

    // 2. Respaldo: campo `detail` directo como string
    if (typeof obj.detail === "string" && obj.detail.trim()) {
      return obj.detail.trim();
    }

    // 3. Respaldo: campo `detail` anidado como objeto { mensaje: string }
    if (typeof obj.detail === "object" && obj.detail !== null) {
      const d = obj.detail as Record<string, unknown>;
      if (typeof d.mensaje === "string" && d.mensaje.trim()) {
        return d.mensaje.trim();
      }
      if (typeof d.motivo === "string" && d.motivo.trim()) {
        return d.motivo.trim();
      }
    }

    // 4. Respaldo genérico: campo `error`
    if (typeof obj.error === "string" && obj.error.trim()) {
      return obj.error.trim();
    }
  }

  if (payload instanceof Error && payload.message.trim()) {
    // Si es un error de red o fetch estándar
    if (/failed to fetch|networkerror|load failed/i.test(payload.message)) {
      return "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";
    }
    return payload.message.trim();
  }

  return fallback;
}
