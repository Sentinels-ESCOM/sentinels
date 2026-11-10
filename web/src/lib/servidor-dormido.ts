import { ErrorApi } from "@/lib/api";

// SP7-A21: la API está en el plan gratuito de Render, que se duerme tras 15 minutos sin uso y
// tarda hasta un minuto en despertar. Mientras, el inicio no debe quedarse en un esqueleto mudo.

/** A partir de aquí se avisa que el servidor está despertando. */
export const ESPERA_AVISO_MS = 5_000;
/** A partir de aquí se deja de esperar y se ofrece «Reintentar». */
export const ESPERA_MAXIMA_MS = 90_000;

export const TEXTO_DESPERTANDO =
  "El servidor está despertando después de un rato sin uso. Puede tardar hasta un minuto; no cierres la página.";
export const MENSAJE_SIN_RESPUESTA =
  "El servidor no respondió en 90 segundos. Revisa tu conexión e inténtalo de nuevo.";

/**
 * Hace la petición con un límite. Si tarda más de `avisoMs` llama a `alTardar` (una vez); si
 * pasa de `maximoMs` cancela la petición y rechaza con ErrorApi(MENSAJE_SIN_RESPUESTA, null).
 * Los demás errores (API apagada, 4xx, 5xx) pasan tal cual.
 */
export function esperarServidor<T>(
  pedir: (signal: AbortSignal) => Promise<T>,
  {
    alTardar,
    avisoMs = ESPERA_AVISO_MS,
    maximoMs = ESPERA_MAXIMA_MS,
  }: { alTardar?: () => void; avisoMs?: number; maximoMs?: number } = {},
): Promise<T> {
  const control = new AbortController();
  return new Promise<T>((resolve, reject) => {
    const aviso = setTimeout(() => alTardar?.(), avisoMs);
    const limite = setTimeout(() => {
      reject(new ErrorApi(MENSAJE_SIN_RESPUESTA, null));
      control.abort();
    }, maximoMs);
    pedir(control.signal)
      .then(resolve, reject)
      .finally(() => {
        clearTimeout(aviso);
        clearTimeout(limite);
      });
  });
}
