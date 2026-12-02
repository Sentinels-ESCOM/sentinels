import type { Hallazgo } from "@/lib/tipos-hallazgo";
import { TIPOS_PROBLEMA, tipoDe, type TipoProblema } from "@/lib/tipos-problema";
import type { Severidad } from "@/components/sentinels/badge-severidad";

// Lógica del tablero rediseñado (SP6-A15). Todo se calcula sobre la misma lista que se muestra,
// así los conteos de la barra de filtros coinciden con los renglones (RF-25).

/** Renglones por página en laptop y por «Ver más» en teléfono (diseño de Luis, S023). */
export const POR_PAGINA = 25;

export const ORDEN_SEVERIDAD: Severidad[] = ["critica", "alta", "media", "baja"];
const SEVERIDADES_VALIDAS: ReadonlySet<string> = new Set(ORDEN_SEVERIDAD);
export const ORDENES_TABLERO = ["severidad", "archivo", "linea"] as const;
const ORDENES_TABLERO_VALIDOS: ReadonlySet<string> = new Set(ORDENES_TABLERO);

export type OrdenTablero = (typeof ORDENES_TABLERO)[number];

export function esOrdenTablero(valor: string): valor is OrdenTablero {
  return ORDENES_TABLERO_VALIDOS.has(valor);
}

export type FiltrosTablero = {
  eje: TipoProblema | null;
  severidades: Severidad[];
  archivo: string | null;
  regla: string | null;
};

export type EstadoTablero = {
  filtros: FiltrosTablero;
  busqueda: string;
  orden: OrdenTablero;
};

export const FILTROS_TABLERO_VACIOS: FiltrosTablero = {
  eje: null,
  severidades: [],
  archivo: null,
  regla: null,
};

export function limpiarFiltrosYBusqueda(estado: EstadoTablero): EstadoTablero {
  return {
    filtros: { ...FILTROS_TABLERO_VACIOS, severidades: [] },
    busqueda: "",
    orden: estado.orden,
  };
}

const PARAMETROS_FILTRO = ["eje", "severidad", "archivo", "regla"] as const;
const PARAMETROS_TABLERO = [...PARAMETROS_FILTRO, "q", "orden"] as const;

export const A_SEVERIDAD: Record<Hallazgo["severidad"], Severidad> = {
  crítica: "critica",
  alta: "alta",
  media: "media",
  baja: "baja",
};

export function contarPorSeveridad(
  hallazgos: Pick<Hallazgo, "severidad">[],
): Record<Severidad, number> {
  const conteo: Record<Severidad, number> = { critica: 0, alta: 0, media: 0, baja: 0 };
  for (const h of hallazgos) conteo[A_SEVERIDAD[h.severidad]] += 1;
  return conteo;
}

/** Sin severidades elegidas pasan todas; `tipo` en null es «Todos». */
export function filtrarHallazgos<T extends Pick<Hallazgo, "severidad" | "rf" | "eje">>(
  hallazgos: T[],
  severidades: Severidad[],
  tipo: TipoProblema | null,
): T[] {
  return filtrarPorFiltrosTablero(hallazgos, {
    ...FILTROS_TABLERO_VACIOS,
    severidades,
    eje: tipo,
  });
}

export function filtrarPorFiltrosTablero<
  T extends Pick<Hallazgo, "severidad" | "rf" | "eje"> &
    Partial<Pick<Hallazgo, "archivo" | "regla">>,
>(hallazgos: T[], filtros: FiltrosTablero): T[] {
  return hallazgos.filter(
    (h) =>
      (filtros.severidades.length === 0 ||
        filtros.severidades.includes(A_SEVERIDAD[h.severidad])) &&
      (filtros.eje === null || tipoDe(h) === filtros.eje) &&
      (filtros.archivo === null || h.archivo === filtros.archivo) &&
      (filtros.regla === null || h.regla === filtros.regla),
  );
}

export function leerFiltrosTablero(
  consulta: string,
  hallazgos: Pick<Hallazgo, "archivo" | "regla">[],
): FiltrosTablero {
  const parametros = new URLSearchParams(consulta);
  const archivos = new Set(hallazgos.map((hallazgo) => hallazgo.archivo));
  const reglas = new Set(hallazgos.map((hallazgo) => hallazgo.regla));
  const eje = parametros.get("eje");
  const severidades = parametros
    .get("severidad")
    ?.split(",")
    .filter((valor): valor is Severidad => SEVERIDADES_VALIDAS.has(valor));
  const archivo = parametros.get("archivo");
  const regla = parametros.get("regla");

  return {
    eje: TIPOS_PROBLEMA.find((tipo) => tipo === eje) ?? null,
    severidades: [...new Set(severidades ?? [])],
    archivo: archivo && archivos.has(archivo) ? archivo : null,
    regla: regla && reglas.has(regla) ? regla : null,
  };
}

export function leerEstadoTablero(
  consulta: string,
  hallazgos: Pick<Hallazgo, "archivo" | "regla">[],
): EstadoTablero {
  const parametros = new URLSearchParams(consulta);
  const orden = parametros.get("orden");

  return {
    filtros: leerFiltrosTablero(consulta, hallazgos),
    busqueda: parametros.get("q") ?? "",
    orden: orden && esOrdenTablero(orden) ? orden : "severidad",
  };
}

function agregarFiltrosAConsulta(
  parametros: URLSearchParams,
  filtros: FiltrosTablero,
): void {
  if (filtros.eje !== null) parametros.set("eje", filtros.eje);
  if (filtros.severidades.length > 0) {
    const seleccionadas = ORDEN_SEVERIDAD.filter((nivel) =>
      filtros.severidades.includes(nivel),
    );
    parametros.set("severidad", seleccionadas.join(","));
  }
  if (filtros.archivo !== null) parametros.set("archivo", filtros.archivo);
  if (filtros.regla !== null) parametros.set("regla", filtros.regla);
}

export function consultaConFiltrosTablero(
  consulta: string,
  filtros: FiltrosTablero,
): string {
  const parametros = new URLSearchParams(consulta);
  for (const parametro of PARAMETROS_FILTRO) parametros.delete(parametro);
  agregarFiltrosAConsulta(parametros, filtros);

  return parametros.toString();
}

export function consultaConEstadoTablero(consulta: string, estado: EstadoTablero): string {
  const parametros = new URLSearchParams(consulta);
  for (const parametro of PARAMETROS_TABLERO) parametros.delete(parametro);
  agregarFiltrosAConsulta(parametros, estado.filtros);
  if (estado.busqueda !== "") parametros.set("q", estado.busqueda);
  parametros.set("orden", estado.orden);
  return parametros.toString();
}

function normalizarTextoBusqueda(texto: string): string {
  return texto
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLocaleLowerCase("es-MX");
}

export function buscarHallazgos<T extends Pick<Hallazgo, "mensaje" | "archivo">>(
  hallazgos: T[],
  busqueda: string,
): T[] {
  const consulta = normalizarTextoBusqueda(busqueda.trim());
  if (!consulta) return hallazgos;

  return hallazgos.filter(
    (hallazgo) =>
      normalizarTextoBusqueda(hallazgo.mensaje).includes(consulta) ||
      normalizarTextoBusqueda(hallazgo.archivo).includes(consulta),
  );
}

/** Crítica primero («Severidad ↓» del diseño); dentro de una severidad respeta el orden de la API. */
export function ordenarPorSeveridad<T extends Pick<Hallazgo, "severidad">>(hallazgos: T[]): T[] {
  return ordenarEstable(
    hallazgos,
    (a, b) =>
      ORDEN_SEVERIDAD.indexOf(A_SEVERIDAD[a.severidad]) -
      ORDEN_SEVERIDAD.indexOf(A_SEVERIDAD[b.severidad]),
  );
}

export function ordenarHallazgos<
  T extends Pick<Hallazgo, "severidad" | "archivo" | "linea">,
>(hallazgos: T[], orden: OrdenTablero): T[] {
  if (orden === "severidad") return ordenarPorSeveridad(hallazgos);
  if (orden === "archivo") {
    return ordenarEstable(hallazgos, (a, b) =>
      a.archivo.localeCompare(b.archivo, "es-MX", { numeric: true, sensitivity: "base" }),
    );
  }
  return ordenarEstable(hallazgos, (a, b) => a.linea - b.linea);
}

function ordenarEstable<T>(elementos: T[], comparar: (a: T, b: T) => number): T[] {
  return elementos
    .map((elemento, indice) => ({ elemento, indice }))
    .sort(
      (a, b) =>
        comparar(a.elemento, b.elemento) || a.indice - b.indice,
    )
    .map(({ elemento }) => elemento);
}

export type Pagina<T> = {
  /** Página efectiva, de 0; si la pedida ya no existe se queda en la última. */
  numero: number;
  paginas: number;
  /** Posición del primer y último renglón, de 1, para «1–25 de 89». */
  desde: number;
  hasta: number;
  total: number;
  items: T[];
};

export function paginar<T>(lista: T[], numero: number, tamano = POR_PAGINA): Pagina<T> {
  const total = lista.length;
  const paginas = Math.max(1, Math.ceil(total / tamano));
  const efectiva = Math.min(Math.max(0, numero), paginas - 1);
  const inicio = efectiva * tamano;
  const items = lista.slice(inicio, inicio + tamano);
  return {
    numero: efectiva,
    paginas,
    desde: total === 0 ? 0 : inicio + 1,
    hasta: inicio + items.length,
    total,
    items,
  };
}

/** «a/b/c.py» → { dir: «a/b/», base: «c.py» }; la columna pinta la carpeta en gris. */
export function partirRuta(archivo: string): { dir: string; base: string } {
  const ruta = rutaVisible(archivo);
  const corte = ruta.lastIndexOf("/") + 1;
  return { dir: ruta.slice(0, corte), base: ruta.slice(corte) };
}

/**
 * S043-P2: la ruta como se muestra, siempre con «/» («tests\test_pedidos.py» → «tests/test_pedidos.py»).
 * Solo para mostrar: lo que se manda a la API sigue siendo la ruta tal como la guardó el análisis.
 */
export function rutaVisible(archivo: string): string {
  return archivo.split("\\").join("/");
}

/** «26 oct 2026, 20:00»; `zona` solo para las pruebas (en la web manda la del navegador). */
export function fechaAnalisis(iso: string, zona?: string): string {
  const fecha = new Date(iso);
  if (Number.isNaN(fecha.getTime())) return "";
  const partes = new Intl.DateTimeFormat("es-MX", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
    timeZone: zona,
  }).formatToParts(fecha);
  const parte = (tipo: Intl.DateTimeFormatPartTypes) =>
    partes.find((p) => p.type === tipo)?.value ?? "";
  const mes = parte("month").replace(".", "");
  return `${parte("day")} ${mes} ${parte("year")}, ${parte("hour")}:${parte("minute")}`;
}
