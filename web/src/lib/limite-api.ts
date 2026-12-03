import { registrarPeticion } from "@/lib/estado-despertando";

// S043-P3: el límite de tiempo y el único reintento de TODAS las llamadas a la API (las que pasan
// por `apiFetch` y la de /health). Complementa a `esperarServidor` (servidor-dormido.ts): las
// pantallas que ya lo usan pasan su propia señal y siguen mandando ellas (90 s); las demás
// llamadas, que antes podían esperar para siempre, tienen aquí su límite.
//
// Grupos (por método; las rutas por grupo están listadas en el reporte S043-P3):
//   · Lectura (GET/HEAD): 20 s. Con un reintento.
//   · Todo lo demás (POST/PUT/DELETE: IA, análisis, crear, borrar…): 95 s, que cubre el tope de 90 s
//     del agente de diagnóstico. NUNCA se reintenta: la cuota y los análisis no se duplican.

export const LIMITE_LECTURA_MS = 20_000;
export const LIMITE_ESCRITURA_MS = 95_000;
export const ESPERA_REINTENTO_MS = 2_000;
/** Respuestas que significan «el servicio no alcanzó a contestar»: Render las da mientras despierta. */
export const ESTADOS_REINTENTABLES: readonly number[] = [502, 503, 504];

/** La petición pasó de su límite sin respuesta. No es un fallo de la API ni del usuario. */
export class TiempoAgotadoError extends Error {
  constructor(public readonly limiteMs: number) {
    super(`La API no respondió en ${Math.round(limiteMs / 1000)} segundos.`);
    this.name = "TiempoAgotadoError";
  }
}

export function esLectura(metodo: string | undefined): boolean {
  const m = (metodo ?? "GET").toUpperCase();
  return m === "GET" || m === "HEAD";
}

/** El límite por omisión de una petición. */
export function limitePorOmision(metodo: string | undefined): number {
  return esLectura(metodo) ? LIMITE_LECTURA_MS : LIMITE_ESCRITURA_MS;
}

export type OpcionesLimite = {
  /** Milisegundos máximos por intento. Por omisión, según el método; `null` = sin límite propio
   *  (quien llama ya manda con su señal, p. ej. `esperarServidor`). */
  limiteMs?: number | null;
  /** Espera entre el intento y su reintento (solo lecturas). */
  esperaReintentoMs?: number;
};

function abortada(signal: AbortSignal | null | undefined): boolean {
  return signal?.aborted === true;
}

function esperar(ms: number, signal: AbortSignal | null | undefined): Promise<void> {
  return new Promise((resolver, rechazar) => {
    if (abortada(signal)) return rechazar(new DOMException("The operation was aborted.", "AbortError"));
    const reloj = setTimeout(() => {
      signal?.removeEventListener("abort", alAbortar);
      resolver();
    }, ms);
    const alAbortar = () => {
      clearTimeout(reloj);
      rechazar(new DOMException("The operation was aborted.", "AbortError"));
    };
    signal?.addEventListener("abort", alAbortar, { once: true });
  });
}

/** Un intento de `fetch` con su límite. Lanza TiempoAgotadoError si se pasa; respeta la señal de quien llama. */
async function intento(url: URL | string, init: RequestInit, limiteMs: number | null): Promise<Response> {
  const control = new AbortController();
  const desdeFuera = init.signal;
  const alAbortarFuera = () => control.abort();
  if (abortada(desdeFuera)) control.abort();
  desdeFuera?.addEventListener("abort", alAbortarFuera, { once: true });
  let agotado = false;
  const reloj =
    limiteMs === null
      ? null
      : setTimeout(() => {
          agotado = true;
          control.abort();
        }, limiteMs);
  try {
    return await fetch(url, { ...init, signal: control.signal });
  } catch (error) {
    if (agotado && limiteMs !== null && !abortada(desdeFuera)) throw new TiempoAgotadoError(limiteMs);
    throw error;
  } finally {
    if (reloj !== null) clearTimeout(reloj);
    desdeFuera?.removeEventListener("abort", alAbortarFuera);
  }
}

/**
 * `fetch` con límite de tiempo y, solo en lecturas, un reintento tras 2 s si hubo fallo de red,
 * tiempo agotado o 502/503/504. Anota la petición para el aviso «despertando».
 * Si el segundo intento también falla, devuelve/lanza lo del segundo.
 */
export async function fetchConLimite(
  url: URL | string,
  init: RequestInit = {},
  { limiteMs, esperaReintentoMs = ESPERA_REINTENTO_MS }: OpcionesLimite = {},
): Promise<Response> {
  const limite = limiteMs === undefined ? limitePorOmision(init.method) : limiteMs;
  const reintentable = esLectura(init.method);
  const terminar = registrarPeticion();
  let contesto = false;
  try {
    for (let numero = 1; ; numero += 1) {
      const ultimo = numero === 2 || !reintentable;
      try {
        const respuesta = await intento(url, init, limite);
        if (!ultimo && ESTADOS_REINTENTABLES.includes(respuesta.status)) {
          await respuesta.body?.cancel().catch(() => undefined);
          await esperar(esperaReintentoMs, init.signal);
          continue;
        }
        contesto = !ESTADOS_REINTENTABLES.includes(respuesta.status);
        return respuesta;
      } catch (error) {
        const esAbortoDeQuienLlama = abortada(init.signal);
        const esFalloDeRed = error instanceof TypeError || error instanceof TiempoAgotadoError;
        if (ultimo || esAbortoDeQuienLlama || !esFalloDeRed) throw error;
        await esperar(esperaReintentoMs, init.signal);
      }
    }
  } finally {
    terminar(contesto);
  }
}
