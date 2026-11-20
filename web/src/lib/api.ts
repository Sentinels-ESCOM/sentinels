import { createSupabaseBrowserClient } from "@/lib/supabase/client";
import { CLAVE_LOCAL_STORAGE_MODELO } from "@/lib/modelo-preferido";

export const MENSAJE_SIN_CONEXION =
  "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";

/**
 * Cabeceras de una petición a la API. Si el cuerpo es texto (JSON.stringify) y nadie dijo el
 * tipo, se manda como JSON: sin esto FastAPI responde 422 «Datos no válidos: cuerpo» (S016).
 * Un FormData (zip) lleva su propio tipo y no se toca.
 * Si el usuario activó un modelo preferido (p. ej. Claude en modo experimental), se inyecta
 * la cabecera X-Modelo-Preferido.
 */
export function prepararCabeceras(init: RequestInit, token: string): Headers {
  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${token}`);
  if (typeof init.body === "string" && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (!headers.has("X-Modelo-Preferido")) {
    try {
      const storage =
        typeof window !== "undefined" && window.localStorage
          ? window.localStorage
          : typeof globalThis !== "undefined"
            ? (globalThis as unknown as { localStorage?: Storage }).localStorage
            : null;
      const modelo = storage?.getItem(CLAVE_LOCAL_STORAGE_MODELO);
      if (modelo && (modelo === "claude" || modelo === "gemini")) {
        headers.set("X-Modelo-Preferido", modelo);
      }
    } catch {
      // Ignora fallo de acceso a localStorage
    }
  }
  return headers;
}

/** La dirección completa de una ruta de la API. */
export function urlApi(path: string): URL {
  if (!path.startsWith("/")) {
    throw new Error("La ruta de la API debe comenzar con '/'.");
  }

  const apiUrl = process.env.NEXT_PUBLIC_API_URL;
  if (!apiUrl) {
    throw new Error("Configura NEXT_PUBLIC_API_URL para consumir la API.");
  }
  return new URL(path, apiUrl);
}

/** El token de la sesión de Supabase con el que se llama a la API. */
export async function tokenDeSesion(): Promise<string> {
  const {
    data: { session },
    error,
  } = await createSupabaseBrowserClient().auth.getSession();

  if (error) {
    throw new Error(`No se pudo obtener la sesión de Supabase: ${error.message}`);
  }
  if (!session) {
    throw new Error("Se requiere una sesión para llamar a la API.");
  }
  return session.access_token;
}

export async function apiFetch(path: string, init: RequestInit = {}) {
  const url = urlApi(path);
  const token = await tokenDeSesion();
  return fetch(url, {
    ...init,
    headers: prepararCabeceras(init, token),
  });
}

/** Error de la API con su estado HTTP y el `detail` en español que manda el servidor. */
export class ErrorApi extends Error {
  constructor(
    message: string,
    public readonly status: number | null,
    public readonly payload?: unknown,
  ) {
    super(message);
    this.name = "ErrorApi";
  }
}

// Contrato v0.8: la API responde {codigo, mensaje} (api/app/errores.py); `detail` queda como respaldo.
function detalle(payload: unknown, status: number): string {
  if (typeof payload === "object" && payload !== null && "mensaje" in payload) {
    const mensaje = (payload as { mensaje: unknown }).mensaje;
    if (typeof mensaje === "string" && mensaje.trim()) return mensaje;
  }
  if (typeof payload === "object" && payload !== null && "detail" in payload) {
    const d = (payload as { detail: unknown }).detail;
    if (typeof d === "string" && d.trim()) return d;
    if (typeof d === "object" && d !== null && "motivo" in d) {
      const motivo = (d as { motivo: unknown }).motivo;
      if (typeof motivo === "string" && motivo.trim()) return motivo;
    }
  }
  return `La API respondió con el estado ${status}.`;
}

/**
 * Lee la respuesta: si no es 2xx lanza ErrorApi con el mensaje del servidor; si es 204 devuelve
 * null; si no, el JSON. Nunca devuelve datos de ejemplo.
 */
export async function leerRespuesta(respuesta: Response): Promise<unknown> {
  let payload: unknown = null;
  if (respuesta.status !== 204) {
    try {
      payload = await respuesta.json();
    } catch {
      payload = null;
    }
  }
  if (!respuesta.ok) {
    throw new ErrorApi(detalle(payload, respuesta.status), respuesta.status, payload);
  }
  return payload;
}

/** apiFetch + leerRespuesta. Un fallo de red se convierte en un mensaje en español. */
export async function apiJson(path: string, init: RequestInit = {}): Promise<unknown> {
  let respuesta: Response;
  try {
    respuesta = await apiFetch(path, init);
  } catch (error) {
    if (error instanceof TypeError) throw new ErrorApi(MENSAJE_SIN_CONEXION, null);
    throw error;
  }
  return leerRespuesta(respuesta);
}
