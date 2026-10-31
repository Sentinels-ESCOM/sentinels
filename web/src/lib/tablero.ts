import type { Hallazgo } from "@/lib/tipos-hallazgo";
import { tipoDe, type TipoProblema } from "@/lib/tipos-problema";
import type { Severidad } from "@/components/sentinels/badge-severidad";

// Lógica del tablero rediseñado (SP6-A15). Todo se calcula sobre la misma lista que se muestra,
// así los conteos de la barra de filtros coinciden con los renglones (RF-25).

/** Renglones por página en laptop y por «Ver más» en teléfono (diseño de Luis, S023). */
export const POR_PAGINA = 25;

export const ORDEN_SEVERIDAD: Severidad[] = ["critica", "alta", "media", "baja"];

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
  return hallazgos.filter(
    (h) =>
      (severidades.length === 0 || severidades.includes(A_SEVERIDAD[h.severidad])) &&
      (tipo === null || tipoDe(h) === tipo),
  );
}

/** Crítica primero («Severidad ↓» del diseño); dentro de una severidad respeta el orden de la API. */
export function ordenarPorSeveridad<T extends Pick<Hallazgo, "severidad">>(hallazgos: T[]): T[] {
  return hallazgos
    .map((h, i) => ({ h, i }))
    .sort(
      (a, b) =>
        ORDEN_SEVERIDAD.indexOf(A_SEVERIDAD[a.h.severidad]) -
          ORDEN_SEVERIDAD.indexOf(A_SEVERIDAD[b.h.severidad]) || a.i - b.i,
    )
    .map(({ h }) => h);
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
  const corte = archivo.lastIndexOf("/") + 1;
  return { dir: archivo.slice(0, corte), base: archivo.slice(corte) };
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
