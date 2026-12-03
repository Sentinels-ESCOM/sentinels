import { createSupabaseBrowserClient } from "@/lib/supabase/client";
import { CLAVE_LOCAL_STORAGE_MODELO } from "@/lib/modelo-preferido";
import { fetchConLimite, TiempoAgotadoError } from "@/lib/limite-api";

export const MENSAJE_SIN_CONEXION =
  "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";
/** S043-P3: la API no contestó dentro del límite de la llamada (lib/limite-api.ts). */
export const MENSAJE_TARDO_DEMASIADO = "La API tardó demasiado; intenta de nuevo.";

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

// --- S042-P3 (T02.5): la sesión venció a media pantalla ---------------------------------------
// Antes la pantalla se quedaba con un error suelto y sin barra. Ahora, sin sesión en el navegador
// o con un 401 `sin_sesion` de la API, se va a /entrar con un aviso que dice por qué.

export const MOTIVO_SESION_VENCIDA = "sesion-vencida";
export const RUTA_SESION_VENCIDA = `/entrar?motivo=${MOTIVO_SESION_VENCIDA}`;
export const MENSAJE_SESION_VENCIDA = "Tu sesión venció; inicia sesión de nuevo.";

// Pantallas que se ven sin sesión: desde ellas nunca se manda a /entrar.
const RUTAS_SIN_SESION = ["/", "/entrar", "/registro", "/recuperar", "/nueva-contrasena", "/diseno"];

/**
 * ¿Esta respuesta de la API significa «ya no hay sesión»? Un 401 con el código `sin_sesion` (o sin
 * código, contrato anterior). El 401 de `/github/*` NO cuenta: ahí significa «GitHub sin conectar»
 * o «permiso retirado» y la pantalla lo resuelve con «Conectar GitHub» (lib/github.ts).
 */
export function esSesionVencida(path: string, status: number, payload: unknown): boolean {
  if (status !== 401) return false;
  if (path === "/github" || path.startsWith("/github/")) return false;
  if (typeof payload === "object" && payload !== null && "codigo" in payload) {
    return (payload as { codigo: unknown }).codigo === "sin_sesion";
  }
  return true;
}

/** Lleva a /entrar con el aviso de sesión vencida. No hace nada fuera del navegador ni en una pantalla pública. */
export function irAEntrarPorSesionVencida(): void {
  if (typeof window === "undefined" || !window.location) return;
  const ruta = window.location.pathname;
  if (RUTAS_SIN_SESION.includes(ruta) || ruta.startsWith("/auth/")) return;
  window.location.assign(RUTA_SESION_VENCIDA);
}

/** Para quien lee la respuesta por su cuenta (subida con XHR): redirige si la sesión venció. */
export function revisarSesion(path: string, status: number, payload: unknown): void {
  if (esSesionVencida(path, status, payload)) irAEntrarPorSesionVencida();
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
    irAEntrarPorSesionVencida();
    throw new ErrorApi(MENSAJE_SESION_VENCIDA, 401, {
      codigo: "sin_sesion",
      mensaje: MENSAJE_SESION_VENCIDA,
    });
  }
  return session.access_token;
}

export async function apiFetch(path: string, init: RequestInit = {}) {
  const url = urlApi(path);
  const token = await tokenDeSesion();
  // S043-P3: toda llamada tiene límite (20 s lecturas, 95 s lo demás) y las lecturas un reintento.
  // Quien manda con su propia señal (esperarServidor, 90 s) conserva su límite: aquí no se acorta.
  let respuesta: Response;
  try {
    respuesta = await fetchConLimite(
      url,
      { ...init, headers: prepararCabeceras(init, token) },
      init.signal ? { limiteMs: null } : {},
    );
  } catch (error) {
    if (error instanceof TiempoAgotadoError) throw new ErrorApi(MENSAJE_TARDO_DEMASIADO, null);
    throw error;
  }
  if (respuesta.status === 401) {
    // Se lee una copia: quien llamó sigue pudiendo leer el cuerpo.
    let payload: unknown = null;
    try {
      payload = await respuesta.clone().json();
    } catch {
      payload = null;
    }
    revisarSesion(path, respuesta.status, payload);
  }
  return respuesta;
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
