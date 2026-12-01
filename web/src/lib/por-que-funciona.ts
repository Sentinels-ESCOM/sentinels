import type { PruebasAlternativas, ValidacionAlternativa } from "@/lib/alternativas";

// Lógica de la sección «¿Por qué funciona?» (SP7-A17, diseño sp07 § Cómo se arma). Todo sale de
// lo que comprobó Sentinels (`veredicto` y `validacion`); ningún texto del modelo entra aquí.
// El archivo de pruebas solo se lee como texto para sacar los nombres de las pruebas: nunca se
// importa ni se ejecuta.

/** Motivo que manda la API cuando `SANDBOX_ENABLED` no es «true» (service_alternativas.py). */
export const MOTIVO_ENTORNO_APAGADO = "entorno aislado apagado";

export function tituloResultado(validacion: ValidacionAlternativa): string {
  if (validacion.estado === "conserva") return "Conserva el comportamiento";
  if (validacion.estado === "rompe") {
    const n = pruebasRotas(validacion);
    return n === 1 ? "Rompe 1 prueba" : `Rompe ${n} pruebas`;
  }
  return "No se pudo validar";
}

/** Cuántas pruebas rompe: los nombres que manda la API o, si no los manda, las que dejaron de pasar. */
export function pruebasRotas(validacion: ValidacionAlternativa): number {
  if (validacion.rotas.length > 0) return validacion.rotas.length;
  return Math.max(validacion.pasan_original - validacion.pasan_corregido, 0);
}

/** Razón de «no se pudo validar» en el texto del diseño; si es otra, la de la API tal cual. */
export function textoMotivo(motivo: string | null): string {
  const limpio = motivo?.trim() ?? "";
  if (!limpio) return "La API no dijo la razón.";
  if (limpio.toLowerCase() === MOTIVO_ENTORNO_APAGADO) {
    return "El entorno aislado no está disponible en el servidor.";
  }
  const conMayuscula = limpio.charAt(0).toUpperCase() + limpio.slice(1);
  return /[.!?]$/.test(conMayuscula) ? conMayuscula : `${conMayuscula}.`;
}

/** Con «no se pudo validar» no se muestra ninguna cifra (A17.3, ni «0 de 0»). */
export function muestraCifras(validacion: ValidacionAlternativa): boolean {
  return validacion.estado !== "no se pudo validar";
}

/**
 * `pruebas.archivo` es «nombre o contenido» (esquema v0.7): si trae saltos de línea es el
 * contenido y se puede desplegar; si no, es solo el nombre.
 */
export function contenidoPruebas(pruebas: PruebasAlternativas): string | null {
  const archivo = pruebas?.archivo;
  return archivo && archivo.includes("\n") ? archivo : null;
}

/** Nombres de las funciones `test_…` del archivo, en orden y sin repetir. */
export function nombresDePruebas(contenido: string): string[] {
  const nombres = [...contenido.matchAll(/^[ \t]*(?:async[ \t]+)?def[ \t]+(test_\w*)[ \t]*\(/gm)].map((m) => m[1]);
  return [...new Set(nombres)];
}

export type PruebaListada = { nombre: string; resultado: "pasa" | "rota" };

/**
 * Lista de pruebas con su resultado. La API solo dice cuáles se rompieron; las que pasan se marcan
 * solo cuando el archivo tiene exactamente las `total` pruebas que contaron (no hubo descartadas):
 * si no, una prueba sin marca podría ser una descartada y se listan nada más las rotas.
 */
export function listaPruebas(
  validacion: ValidacionAlternativa,
  pruebas: PruebasAlternativas,
): PruebaListada[] {
  if (!muestraCifras(validacion)) return [];
  const rotas = new Set(validacion.rotas);
  const contenido = contenidoPruebas(pruebas);
  const nombres = contenido ? nombresDePruebas(contenido) : [];
  if (nombres.length > 0 && nombres.length === validacion.total) {
    return nombres.map((nombre) => ({ nombre, resultado: rotas.has(nombre) ? "rota" : "pasa" }));
  }
  return validacion.rotas.map((nombre) => ({ nombre, resultado: "rota" }));
}

export function textoOrigen(pruebas: PruebasAlternativas): string | null {
  if (!pruebas) return null;
  if (pruebas.origen === "ia") {
    return "Pruebas generadas por la IA: el proyecto no traía pruebas. Solo cuentan las que pasan con el código original.";
  }
  return "Pruebas del proyecto. Solo cuentan las que pasan con el código original.";
}
