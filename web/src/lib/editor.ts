import type { Severidad } from "@/components/sentinels/badge-severidad";
import { ErrorApi } from "@/lib/api";
import { A_SEVERIDAD } from "@/lib/tablero";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

// Editor de código del proyecto (SP8-A32.2, S033-P5; design/pantallas/sp08/README.md §10).
// Lógica sin pantalla: se prueba con vitest. El contenido del editor es DATO: aquí solo se compara
// como texto y se manda a la API; nunca se evalúa (nada de eval ni new Function).

// --- Árbol de archivos -----------------------------------------------------------------------

export type ArchivoProyecto = { ruta: string; lineas: number; analizable: boolean };

export type NodoArbol =
  | { tipo: "carpeta"; nombre: string; ruta: string; hijos: NodoArbol[] }
  | { tipo: "archivo"; nombre: string; ruta: string; editable: boolean };

/** Solo los .py se abren en el editor; los demás se listan sin abrirse. */
export function esEditable(ruta: string): boolean {
  return ruta.toLowerCase().endsWith(".py");
}

function ordenar(nodos: NodoArbol[]): NodoArbol[] {
  nodos.sort((a, b) => {
    if (a.tipo !== b.tipo) return a.tipo === "carpeta" ? -1 : 1;
    return a.nombre.localeCompare(b.nombre, "es");
  });
  for (const n of nodos) if (n.tipo === "carpeta") ordenar(n.hijos);
  return nodos;
}

/** Arma el árbol desde las rutas planas de GET …/archivos («a/b/c.py»). Carpetas primero. */
export function armarArbol(archivos: Pick<ArchivoProyecto, "ruta">[]): NodoArbol[] {
  const raiz: NodoArbol[] = [];
  for (const { ruta } of archivos) {
    const partes = ruta.split("/").filter(Boolean);
    let nivel = raiz;
    let camino = "";
    partes.forEach((parte, i) => {
      camino = camino ? `${camino}/${parte}` : parte;
      if (i === partes.length - 1) {
        nivel.push({ tipo: "archivo", nombre: parte, ruta, editable: esEditable(ruta) });
        return;
      }
      let carpeta = nivel.find((n): n is Extract<NodoArbol, { tipo: "carpeta" }> => n.tipo === "carpeta" && n.nombre === parte);
      if (!carpeta) {
        carpeta = { tipo: "carpeta", nombre: parte, ruta: camino, hijos: [] };
        nivel.push(carpeta);
      }
      nivel = carpeta.hijos;
    });
  }
  return ordenar(raiz);
}

// --- Líneas cambiadas sin guardar ------------------------------------------------------------

/** Tope de `a.length * b.length` para calcular por diferencias; arriba se usa el recorte de respaldo. */
const TOPE_COSTO_DIFERENCIAS = 4_000_000;

/**
 * Qué líneas del texto actual cambiaron respecto al guardado (1-based) y cuántas cuentan como
 * «cambiadas». Se calcula por diferencias: subsecuencia común más larga por líneas.
 * `lineas` = líneas del actual que no están en la subsecuencia (agregadas o modificadas);
 * `total` = máx(esas, las del guardado que no están en ella), así un cambio de una línea cuenta 1
 * y una línea borrada cuenta 1 aunque no haya línea nueva que marcar.
 *
 * Si `a.length * b.length` pasa de TOPE_COSTO_DIFERENCIAS se conserva el cálculo anterior (recortar
 * lo común al inicio y al final; todo lo de en medio cambió): menos exacto pero de costo lineal.
 */
export function lineasCambiadas(guardado: string, actual: string): { lineas: number[]; total: number } {
  if (guardado === actual) return { lineas: [], total: 0 };
  const a = guardado.split("\n");
  const b = actual.split("\n");
  if (a.length * b.length > TOPE_COSTO_DIFERENCIAS) return lineasCambiadasPorRecorte(a, b);

  // Se recorta lo común en los extremos y la tabla se arma solo sobre lo de en medio.
  let inicio = 0;
  while (inicio < a.length && inicio < b.length && a[inicio] === b[inicio]) inicio += 1;
  let finA = a.length;
  let finB = b.length;
  while (finA > inicio && finB > inicio && a[finA - 1] === b[finB - 1]) {
    finA -= 1;
    finB -= 1;
  }
  const n = finA - inicio;
  const m = finB - inicio;
  const ancho = m + 1;
  // lcs[i * ancho + j] = largo de la subsecuencia común de a[inicio+i..finA) y b[inicio+j..finB).
  const lcs = new Uint16Array((n + 1) * ancho);
  for (let i = n - 1; i >= 0; i -= 1) {
    for (let j = m - 1; j >= 0; j -= 1) {
      lcs[i * ancho + j] =
        a[inicio + i] === b[inicio + j]
          ? lcs[(i + 1) * ancho + j + 1] + 1
          : Math.max(lcs[(i + 1) * ancho + j], lcs[i * ancho + j + 1]);
    }
  }
  const lineas: number[] = [];
  let borradas = 0;
  let i = 0;
  let j = 0;
  while (i < n && j < m) {
    if (a[inicio + i] === b[inicio + j]) {
      i += 1;
      j += 1;
    } else if (lcs[(i + 1) * ancho + j] >= lcs[i * ancho + j + 1]) {
      borradas += 1;
      i += 1;
    } else {
      lineas.push(inicio + j + 1);
      j += 1;
    }
  }
  borradas += n - i;
  for (; j < m; j += 1) lineas.push(inicio + j + 1);
  return { lineas, total: Math.max(lineas.length, borradas, 1) };
}

function lineasCambiadasPorRecorte(a: string[], b: string[]): { lineas: number[]; total: number } {
  let inicio = 0;
  while (inicio < a.length && inicio < b.length && a[inicio] === b[inicio]) inicio += 1;
  let finA = a.length - 1;
  let finB = b.length - 1;
  while (finA >= inicio && finB >= inicio && a[finA] === b[finB]) {
    finA -= 1;
    finB -= 1;
  }
  const lineas: number[] = [];
  for (let i = inicio; i <= finB; i += 1) lineas.push(i + 1);
  const borradas = finA - inicio + 1;
  return { lineas, total: Math.max(lineas.length, borradas, 1) };
}

export function textoCambiosSinGuardar(total: number): string {
  return `${total} ${total === 1 ? "línea cambiada" : "líneas cambiadas"} sin guardar`;
}

// --- Hallazgos por archivo -------------------------------------------------------------------

const ORDEN_SEVERIDAD: Record<Severidad, number> = { critica: 0, alta: 1, media: 2, baja: 3 };

export type HallazgoEditor = {
  id: string;
  linea: number;
  regla: string;
  mensaje: string;
  severidad: Severidad;
};

export type ResumenArchivo = { criticas: number; altas: number; hallazgos: HallazgoEditor[] };

/** Por ruta: críticas y altas (para el árbol) y la lista ordenada por severidad y línea (panel). */
export function hallazgosPorArchivo(
  hallazgos: Pick<Hallazgo, "id" | "archivo" | "linea" | "regla" | "mensaje" | "severidad">[],
): Map<string, ResumenArchivo> {
  const mapa = new Map<string, ResumenArchivo>();
  for (const h of hallazgos) {
    const severidad = A_SEVERIDAD[h.severidad];
    if (!severidad) continue;
    const resumen = mapa.get(h.archivo) ?? { criticas: 0, altas: 0, hallazgos: [] };
    if (severidad === "critica") resumen.criticas += 1;
    if (severidad === "alta") resumen.altas += 1;
    resumen.hallazgos.push({ id: h.id, linea: h.linea, regla: h.regla, mensaje: h.mensaje, severidad });
    mapa.set(h.archivo, resumen);
  }
  for (const resumen of mapa.values()) {
    resumen.hallazgos.sort((x, y) => ORDEN_SEVERIDAD[x.severidad] - ORDEN_SEVERIDAD[y.severidad] || x.linea - y.linea);
  }
  return mapa;
}

// --- Guardar (PUT) y, si se pidió, analizar (POST) ---------------------------------------------

export const MENSAJE_CONFLICTO = (version: number | null) =>
  `Alguien guardó otra versión mientras editabas. Copia tus cambios y recarga para ver la versión ${version ?? "más reciente"}.`;

export type ResultadoGuardado =
  | { tipo: "guardado"; version: number; analizado: boolean; errorAnalisis: string | null }
  | { tipo: "conflicto"; versionActual: number | null; mensaje: string }
  | { tipo: "error"; mensaje: string };

type PedirJson = (ruta: string, init?: RequestInit) => Promise<unknown>;

/**
 * «Guardar versión N+1» y «Guardar y analizar». PUT con la versión que se abrió; si `analizar`,
 * después el POST …/analisis que ya existe. Un 409 no pierde nada: se devuelve el mensaje y la
 * versión vigente para que la pantalla conserve lo escrito.
 */
export async function guardarArchivo(
  pedir: PedirJson,
  datos: { proyectoId: string; ruta: string; contenido: string; version: number; analizar: boolean },
): Promise<ResultadoGuardado> {
  const id = encodeURIComponent(datos.proyectoId);
  let version: number;
  try {
    const respuesta = (await pedir(`/proyectos/${id}/archivos/contenido`, {
      method: "PUT",
      body: JSON.stringify({ ruta: datos.ruta, contenido: datos.contenido, version: datos.version }),
    })) as { version?: unknown };
    if (typeof respuesta?.version !== "number") return { tipo: "error", mensaje: "La API respondió algo que no se pudo leer." };
    version = respuesta.version;
  } catch (error) {
    if (error instanceof ErrorApi && error.status === 409) {
      let versionActual: number | null = null;
      try {
        const lista = (await pedir(`/proyectos/${id}/archivos`)) as { version?: unknown };
        versionActual = typeof lista?.version === "number" ? lista.version : null;
      } catch {
        versionActual = null;
      }
      return { tipo: "conflicto", versionActual, mensaje: MENSAJE_CONFLICTO(versionActual) };
    }
    return { tipo: "error", mensaje: error instanceof Error ? error.message : "No se pudo guardar." };
  }
  if (!datos.analizar) return { tipo: "guardado", version, analizado: false, errorAnalisis: null };
  try {
    await pedir(`/proyectos/${id}/analisis`, { method: "POST" });
    return { tipo: "guardado", version, analizado: true, errorAnalisis: null };
  } catch (error) {
    return {
      tipo: "guardado",
      version,
      analizado: false,
      errorAnalisis: error instanceof Error ? error.message : "No se pudo analizar.",
    };
  }
}

// --- Ver una versión anterior de un archivo (SP9-A20.2) -------------------------------------

export type ResultadoVersion =
  | { tipo: "ok"; contenido: string; guardadoEn: string }
  | { tipo: "sin_archivo" }
  | { tipo: "error"; mensaje: string };

/** GET /proyectos/{id}/versiones/{version}/contenido?ruta= . Un 404 es «esa versión no tiene el archivo». */
export async function leerVersionArchivo(
  pedir: PedirJson,
  datos: { proyectoId: string; version: number; ruta: string },
): Promise<ResultadoVersion> {
  const id = encodeURIComponent(datos.proyectoId);
  try {
    const r = (await pedir(
      `/proyectos/${id}/versiones/${datos.version}/contenido?ruta=${encodeURIComponent(datos.ruta)}`,
    )) as { contenido?: unknown; guardado_en?: unknown };
    if (typeof r?.contenido !== "string") return { tipo: "error", mensaje: "La API respondió algo que no se pudo leer." };
    return { tipo: "ok", contenido: r.contenido, guardadoEn: typeof r.guardado_en === "string" ? r.guardado_en : "" };
  } catch (error) {
    if (error instanceof ErrorApi && error.status === 404) return { tipo: "sin_archivo" };
    return { tipo: "error", mensaje: error instanceof Error ? error.message : "No se pudo leer esa versión." };
  }
}

/**
 * La comparación de una versión anterior con la vigente guardada del mismo archivo: `lineas` son las
 * líneas (1-based) del texto de la versión que no están en la vigente, y `total` cuenta por diferencias
 * (la misma `lineasCambiadas` del editor, no otra).
 */
export function compararConVigente(vigente: string, deLaVersion: string): { lineas: number[]; total: number } {
  return lineasCambiadas(vigente, deLaVersion);
}

export function textoComparacion(total: number, versionVigente: number): string {
  return total === 0
    ? `Igual a la versión vigente (${versionVigente}).`
    : `${total} ${total === 1 ? "línea distinta" : "líneas distintas"} de la versión vigente (${versionVigente}).`;
}

// --- Estado de las pestañas abiertas ---------------------------------------------------------

export type ArchivoAbierto = { ruta: string; guardado: string; actual: string };

/** Una versión anterior de un archivo abierta en solo lectura (SP9-A20.2). No toca `abiertos`. */
export type VistaVersion = {
  version: number;
  ruta: string;
  guardadoEn: string;
  carga:
    | { tipo: "cargando" }
    | { tipo: "sin_archivo" }
    | { tipo: "error"; mensaje: string }
    | { tipo: "listo"; contenido: string };
};

export type EstadoEditor = {
  version: number;
  abiertos: ArchivoAbierto[];
  activo: string | null;
  conflicto: string | null;
  vista: VistaVersion | null;
};

export type AccionEditor =
  | { tipo: "abrir"; ruta: string; contenido: string }
  | { tipo: "activar"; ruta: string }
  | { tipo: "cerrar"; ruta: string }
  | { tipo: "editar"; ruta: string; contenido: string }
  | { tipo: "guardado"; ruta: string; version: number }
  | { tipo: "conflicto"; mensaje: string }
  | { tipo: "descartar"; ruta: string }
  | { tipo: "ver_version"; version: number; ruta: string; guardadoEn: string }
  | { tipo: "version_leida"; version: number; ruta: string; resultado: ResultadoVersion }
  | { tipo: "volver" };

export function reducirEditor(estado: EstadoEditor, accion: AccionEditor): EstadoEditor {
  switch (accion.tipo) {
    case "abrir": {
      const ya = estado.abiertos.some((a) => a.ruta === accion.ruta);
      return {
        ...estado,
        vista: null,
        activo: accion.ruta,
        abiertos: ya
          ? estado.abiertos
          : [...estado.abiertos, { ruta: accion.ruta, guardado: accion.contenido, actual: accion.contenido }],
      };
    }
    case "activar":
      return { ...estado, activo: accion.ruta, vista: null };
    case "cerrar": {
      const abiertos = estado.abiertos.filter((a) => a.ruta !== accion.ruta);
      const activo = estado.activo === accion.ruta ? (abiertos.at(-1)?.ruta ?? null) : estado.activo;
      return { ...estado, abiertos, activo, vista: estado.vista?.ruta === accion.ruta ? null : estado.vista };
    }
    case "editar":
      return {
        ...estado,
        abiertos: estado.abiertos.map((a) => (a.ruta === accion.ruta ? { ...a, actual: accion.contenido } : a)),
      };
    case "guardado":
      // Lo guardado pasa a ser la base; la versión sube. Los demás archivos conservan sus cambios.
      return {
        ...estado,
        version: accion.version,
        conflicto: null,
        abiertos: estado.abiertos.map((a) => (a.ruta === accion.ruta ? { ...a, guardado: a.actual } : a)),
      };
    case "conflicto":
      // Nada de lo escrito se pierde: solo se muestra el mensaje.
      return { ...estado, conflicto: accion.mensaje };
    case "descartar":
      return {
        ...estado,
        abiertos: estado.abiertos.map((a) => (a.ruta === accion.ruta ? { ...a, actual: a.guardado } : a)),
      };
    case "ver_version":
      return {
        ...estado,
        vista: { version: accion.version, ruta: accion.ruta, guardadoEn: accion.guardadoEn, carga: { tipo: "cargando" } },
      };
    case "version_leida": {
      // Una respuesta tardía de una vista que ya se cerró (o cambió) se descarta.
      const vista = estado.vista;
      if (!vista || vista.version !== accion.version || vista.ruta !== accion.ruta) return estado;
      const r = accion.resultado;
      const carga: VistaVersion["carga"] =
        r.tipo === "ok" ? { tipo: "listo", contenido: r.contenido } : r.tipo === "sin_archivo" ? { tipo: "sin_archivo" } : r;
      return { ...estado, vista: { ...vista, guardadoEn: r.tipo === "ok" ? r.guardadoEn : vista.guardadoEn, carga } };
    }
    case "volver":
      // Solo se cierra la vista: los textos abiertos (y lo escrito sin guardar) no se tocan.
      return { ...estado, vista: null };
  }
}

export function tieneCambios(archivo: ArchivoAbierto | undefined): boolean {
  return Boolean(archivo && archivo.actual !== archivo.guardado);
}

export function hayCambiosSinGuardar(estado: EstadoEditor): boolean {
  return estado.abiertos.some(tieneCambios);
}

// --- Salir con cambios -----------------------------------------------------------------------

export const TEXTO_SALIR = "Tienes cambios sin guardar en el editor. ¿Salir de todas formas? Se perderán.";

/** ¿Hay que preguntar antes de seguir este enlace? Solo con cambios y si sale de la página del editor. */
export function debeAvisarAlSalir(sucio: boolean, href: string | null, paginaActual: string, origen: string): boolean {
  if (!sucio || !href) return false;
  let destino: URL;
  try {
    destino = new URL(href, origen);
  } catch {
    return false;
  }
  if (destino.origin !== origen) return true;
  return destino.pathname !== paginaActual;
}
