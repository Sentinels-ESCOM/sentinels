import { ErrorApi } from "@/lib/api";
import { esDatosInicio } from "@/lib/inicio";
import { esperarServidor } from "@/lib/servidor-dormido";

// S043-P2: el último análisis de cada tarjeta de /proyectos.
//
// Antes cada tarjeta pedía el suyo (32 proyectos = 32 peticiones al mismo tiempo, cada una espera la
// sesión y a la API en reposo) y la tarjeta se quedaba en «Consultando…» para siempre. Ahora:
//   1. UNA petición a GET /inicio resuelve a los proyectos que trae (hasta 5: los analizados más
//      recientes y, si sobra lugar, otros sin analizar). Lo que trae es definitivo.
//   2. Los demás se piden de uno en uno, con pocas a la vez y un tope de tiempo cada una.
// Toda tarjeta termina en «con-analisis», «sin-analisis» o «error»: ninguna queda cargando.

export type UltimoAnalisis =
  | { estado: "cargando" }
  | { estado: "con-analisis"; total: number; creadoEn: string }
  | { estado: "sin-analisis" }
  | { estado: "error" };

/** Una petición a la API: devuelve el JSON o lanza ErrorApi. */
export type PedirApi = (ruta: string, signal: AbortSignal) => Promise<unknown>;

export const PETICIONES_A_LA_VEZ = 3;
export const ESPERA_POR_PROYECTO_MS = 10_000;

function leerUltimo(dato: unknown): UltimoAnalisis {
  if (typeof dato === "object" && dato !== null) {
    const d = dato as Record<string, unknown>;
    if (typeof d.total === "number" && typeof d.creado_en === "string") {
      return { estado: "con-analisis", total: d.total, creadoEn: d.creado_en };
    }
  }
  return { estado: "error" };
}

async function pedirUno(
  id: string,
  pedir: PedirApi,
  maximoMs: number,
): Promise<UltimoAnalisis> {
  try {
    const dato = await esperarServidor((signal) => pedir(`/proyectos/${id}/analisis/ultimo`, signal), {
      maximoMs,
    });
    return leerUltimo(dato);
  } catch (error) {
    // El proyecto salió de la lista del usuario: un 404 aquí es «todavía sin análisis».
    if (error instanceof ErrorApi && error.status === 404) return { estado: "sin-analisis" };
    return { estado: "error" };
  }
}

/** Un proyecto de GET /proyectos. S043-P5: `ultimo_analisis` viene en la lista (con valor, o null si nunca
 *  se analizó); si la API es la vieja, no viene y `undefined` significa «no lo sé». */
export type ProyectoDeLista = {
  id: string;
  ultimo_analisis?: { total: number; creado_en: string } | null;
};

function delaLista(valor: ProyectoDeLista["ultimo_analisis"]): UltimoAnalisis | null {
  if (valor === null) return { estado: "sin-analisis" };
  if (valor !== undefined && typeof valor.total === "number" && typeof valor.creado_en === "string") {
    return { estado: "con-analisis", total: valor.total, creadoEn: valor.creado_en };
  }
  return null; // ausente o malformado: se pide aparte
}

/**
 * S043-P5: lo que ya trae la lista se usa tal cual y NO se pide nada más; solo los proyectos cuya
 * fila no trae `ultimo_analisis` (API vieja) siguen el camino de P2 (`cargarUltimosAnalisis`).
 * Así el orden del deploy (API o web primero) no rompe nada.
 */
export async function resolverUltimosDeLista(
  proyectos: ProyectoDeLista[],
  pedir: PedirApi,
  alResolver: (id: string, ultimo: UltimoAnalisis) => void,
  opciones: { alALaVez?: number; maximoMs?: number } = {},
): Promise<void> {
  const faltan: string[] = [];
  for (const proyecto of proyectos) {
    const ultimo = delaLista(proyecto.ultimo_analisis);
    if (ultimo) alResolver(proyecto.id, ultimo);
    else faltan.push(proyecto.id);
  }
  await cargarUltimosAnalisis(faltan, pedir, alResolver, opciones);
}

/**
 * Resuelve el último análisis de cada proyecto y avisa con `alResolver` en cuanto sabe cada uno.
 * Termina cuando todos tienen estado final; nunca rechaza.
 */
export async function cargarUltimosAnalisis(
  ids: string[],
  pedir: PedirApi,
  alResolver: (id: string, ultimo: UltimoAnalisis) => void,
  { alALaVez = PETICIONES_A_LA_VEZ, maximoMs = ESPERA_POR_PROYECTO_MS } = {},
): Promise<void> {
  if (ids.length === 0) return;
  const pendientes = new Set(ids);

  try {
    const inicio = await esperarServidor((signal) => pedir("/inicio", signal), { maximoMs });
    if (esDatosInicio(inicio)) {
      for (const proyecto of inicio.proyectos) {
        if (!pendientes.delete(proyecto.id)) continue;
        const ultimo = proyecto.ultimo_analisis;
        alResolver(
          proyecto.id,
          ultimo
            ? { estado: "con-analisis", total: ultimo.total, creadoEn: ultimo.creado_en }
            : { estado: "sin-analisis" },
        );
      }
    }
  } catch {
    // Sin /inicio no se pierde nada: los proyectos se piden uno por uno.
  }

  const cola = [...pendientes];
  const trabajador = async () => {
    for (let id = cola.shift(); id !== undefined; id = cola.shift()) {
      alResolver(id, await pedirUno(id, pedir, maximoMs));
    }
  };
  await Promise.all(Array.from({ length: Math.min(alALaVez, cola.length) }, trabajador));
}
