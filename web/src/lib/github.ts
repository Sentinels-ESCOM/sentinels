import { apiJson, ErrorApi } from "@/lib/api";

// GitHub con tu cuenta, lado web (SP5-A11). La API es de Juan José (SP5-A10, ADR-0010):
// la web nunca ve ni guarda un token de GitHub; solo manda `code`, `installation_id` y
// `state` a la API y recibe nombres de repositorios.
//
// SUPUESTO A CONFIRMAR CON JUAN JOSÉ (A10): el contrato v0.4 todavía no trae
// `GET /github/instalar` ni `POST /github/conexion` (ADR-0010 § Consecuencias). Aquí se
// asume que `GET /github/instalar` responde `{url}`. Si usa otro nombre, solo cambia
// `pedirInstalacion`.

export interface RepositorioGithub {
  nombre: string;
  privado: boolean;
  actualizado: string;
}

export type EstadoGithub =
  | { tipo: "cargando" }
  | { tipo: "sin-conexion"; mensaje: string }
  | { tipo: "no-disponible"; mensaje: string }
  | { tipo: "error"; mensaje: string }
  | { tipo: "conectado"; repos: RepositorioGithub[] };

export const MENSAJE_SIN_CONEXION_GITHUB =
  "Conecta tu cuenta de GitHub para ver los repositorios que autorizaste.";
export const MENSAJE_GITHUB_NO_DISPONIBLE =
  "La conexión con GitHub todavía no está disponible en el servidor. Mientras tanto usa la URL pública.";

// Proyecto al que se regresa después de instalar la app en GitHub (no es un secreto).
export const CLAVE_PROYECTO_RETORNO = "sentinels-github-retorno";

/**
 * Traduce el error de `GET /github/repos` a lo que ve el usuario. En ningún caso se conserva
 * la lista anterior: un permiso retirado o la API apagada no muestran repositorios viejos.
 */
export function estadoDesdeError(error: unknown): EstadoGithub {
  if (error instanceof ErrorApi && error.status === 401) {
    // Sin conexión, permiso retirado o app desinstalada: la API dice cuál en `detail`
    return { tipo: "sin-conexion", mensaje: error.message || MENSAJE_SIN_CONEXION_GITHUB };
  }
  if (error instanceof ErrorApi && error.status === 404) {
    // La ruta no existe todavía en el servidor desplegado (A10 sin integrar)
    return { tipo: "no-disponible", mensaje: MENSAJE_GITHUB_NO_DISPONIBLE };
  }
  return {
    tipo: "error",
    mensaje: error instanceof Error ? error.message : "No se pudo consultar GitHub.",
  };
}

export async function leerRepos(): Promise<EstadoGithub> {
  try {
    const repos = (await apiJson("/github/repos")) as RepositorioGithub[];
    return { tipo: "conectado", repos: Array.isArray(repos) ? repos : [] };
  } catch (error) {
    return estadoDesdeError(error);
  }
}

export async function pedirInstalacion(): Promise<string> {
  const data = (await apiJson("/github/instalar")) as { url?: unknown };
  if (typeof data?.url !== "string" || !data.url.startsWith("https://github.com/")) {
    throw new Error("La API no devolvió una dirección de GitHub válida.");
  }
  return data.url;
}

export interface ParametrosRegreso {
  code: string;
  installation_id: string;
  state: string;
}

/**
 * Lee lo que GitHub agrega a /github/callback al terminar la instalación. Devuelve null si
 * falta algo (el usuario canceló o la dirección se abrió a mano).
 */
export function leerParametrosRegreso(params: URLSearchParams): ParametrosRegreso | null {
  const code = params.get("code")?.trim();
  const installationId = params.get("installation_id")?.trim();
  const state = params.get("state")?.trim();
  if (!code || !installationId || !state || !/^\d+$/.test(installationId)) return null;
  return { code, installation_id: installationId, state };
}

export async function conectarGithub(parametros: ParametrosRegreso): Promise<void> {
  await apiJson("/github/conexion", { method: "POST", body: JSON.stringify(parametros) });
}

export async function desconectarGithub(): Promise<void> {
  await apiJson("/github/conexion", { method: "DELETE" });
}

/** Ruta interna a la que se vuelve tras conectar; solo acepta `/proyectos/<id>`. */
export function rutaRetorno(guardada: string | null): string {
  return guardada && /^\/proyectos\/[A-Za-z0-9-]+$/.test(guardada) ? guardada : "/proyectos";
}
