/**
 * Utilidades de navegación y prevención de Open Redirect (SP5-A13.2 / CWE-601).
 */

/**
 * Sanitiza una ruta de retorno garantizando que sea una dirección relativa
 * perteneciente a la propia aplicación web.
 *
 * Rechaza:
 * - Direcciones absolutas externas (http://, https://, etc.)
 * - URLs relativas de protocolo (//ejemplo.com)
 * - Rutas con barras invertidas (/\\ejemplo.com) usadas para evadir filtros
 * - Esquemas no seguros (javascript:, data:, vbscript:, etc.)
 * - Valores vacíos, nulos o que no comiencen con '/'
 *
 * @param candidata - Valor obtenido del parámetro de búsqueda (ej. `?volver=...`)
 * @param fallback - Ruta de respaldo segura dentro del sistema (por defecto `/proyectos`)
 * @returns Ruta relativa interna segura
 */
export function sanitizarRutaRetorno(
  candidata: string | null | undefined,
  fallback: string = "/proyectos",
): string {
  if (!candidata || typeof candidata !== "string") {
    return fallback;
  }

  const limpia = candidata.trim();

  // Debe comenzar estrictamente con una sola '/'
  if (!limpia.startsWith("/") || limpia.startsWith("//") || limpia.startsWith("/\\")) {
    return fallback;
  }

  // Rechazar si contiene barra invertida en cualquier parte antes del primer separador de consulta
  const soloRuta = limpia.split(/[?#]/)[0];
  if (soloRuta.includes("\\")) {
    return fallback;
  }

  // Rechazar esquemas incrustados antes de la ruta (ej. "/javascript:", "/https:")
  if (/^\/[a-zA-Z][a-zA-Z0-9+.-]*:/.test(limpia)) {
    return fallback;
  }

  try {
    const dummyBase = "http://sentinels.local";
    const parsed = new URL(limpia, dummyBase);

    // Debe conservar el origen simulado interno
    if (parsed.origin !== dummyBase) {
      return fallback;
    }

    // Retorna estrictamente pathname + search + hash
    return `${parsed.pathname}${parsed.search}${parsed.hash}`;
  } catch {
    return fallback;
  }
}

/**
 * Genera el texto accesible y claro para el botón de regreso según el destino.
 */
export function obtenerTextoRetorno(rutaRetorno: string): string {
  if (
    rutaRetorno.includes("hallazgo") ||
    rutaRetorno.includes("#H") ||
    rutaRetorno.includes("#")
  ) {
    return "Volver al hallazgo";
  }
  return "Volver al proyecto";
}

/**
 * Tablero con un hallazgo abierto (SP7-A20): el detalle se abre desde `#hallazgo-<id>`. Es la ruta
 * a la que regresa la aceptación de IA cuando se pidió desde un hallazgo.
 */
export function rutaHallazgo(proyectoId: string, hallazgoId: string): string {
  return `/proyectos/${encodeURIComponent(proyectoId)}/analisis#hallazgo-${encodeURIComponent(hallazgoId)}`;
}

/** El id del hallazgo de un `#hallazgo-<id>`; cualquier otro hash da null. */
export function hallazgoDesdeHash(hash: string): string | null {
  const coincidencia = /^#hallazgo-(.+)$/.exec(hash);
  if (!coincidencia) return null;
  try {
    return decodeURIComponent(coincidencia[1]);
  } catch {
    return null;
  }
}
