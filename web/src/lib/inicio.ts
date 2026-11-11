import type { Severidad } from "@/components/sentinels/badge-severidad";

// GET /inicio (SP8-A31, S033-P3). La API usa las severidades con acento («crítica»); los
// componentes de la web, sin acento («critica»).
export type SeveridadApi = "crítica" | "alta" | "media" | "baja";
export type ConteoApi = Record<SeveridadApi, number>;

export type ResumenAnalisisInicio = {
  id: string;
  creado_en: string;
  total: number;
  por_severidad: ConteoApi;
};

export type ProyectoInicio = {
  id: string;
  nombre: string;
  /** Siempre null por ahora: la base no guarda de dónde vino el código. */
  origen: string | null;
  ultimo_analisis: ResumenAnalisisInicio | null;
};

export type ActividadInicio = {
  tipo: "analisis";
  proyecto_id: string;
  proyecto: string;
  creado_en: string;
  total: number;
};

export type DatosInicio = {
  total_proyectos: number;
  ultimo_analisis_en: string | null;
  hallazgos: ConteoApi;
  proyectos: ProyectoInicio[];
  actividad: ActividadInicio[];
};

const SEVERIDADES_API: SeveridadApi[] = ["crítica", "alta", "media", "baja"];

function esEntero(v: unknown): v is number {
  return typeof v === "number" && Number.isInteger(v) && v >= 0;
}

function esConteo(v: unknown): v is ConteoApi {
  if (typeof v !== "object" || v === null) return false;
  return SEVERIDADES_API.every((s) => esEntero((v as Record<string, unknown>)[s]));
}

function esResumen(v: unknown): v is ResumenAnalisisInicio {
  if (typeof v !== "object" || v === null) return false;
  const r = v as Record<string, unknown>;
  return typeof r.id === "string" && typeof r.creado_en === "string" && esEntero(r.total) && esConteo(r.por_severidad);
}

function esProyecto(v: unknown): v is ProyectoInicio {
  if (typeof v !== "object" || v === null) return false;
  const p = v as Record<string, unknown>;
  return (
    typeof p.id === "string" &&
    typeof p.nombre === "string" &&
    (p.origen === null || typeof p.origen === "string") &&
    (p.ultimo_analisis === null || esResumen(p.ultimo_analisis))
  );
}

function esActividad(v: unknown): v is ActividadInicio {
  if (typeof v !== "object" || v === null) return false;
  const a = v as Record<string, unknown>;
  return (
    a.tipo === "analisis" &&
    typeof a.proyecto_id === "string" &&
    typeof a.proyecto === "string" &&
    typeof a.creado_en === "string" &&
    esEntero(a.total)
  );
}

/** Nunca se pintan datos que no cumplen el contrato: o vienen completos, o se muestra el error. */
export function esDatosInicio(v: unknown): v is DatosInicio {
  if (typeof v !== "object" || v === null) return false;
  const d = v as Record<string, unknown>;
  return (
    esEntero(d.total_proyectos) &&
    (d.ultimo_analisis_en === null || typeof d.ultimo_analisis_en === "string") &&
    esConteo(d.hallazgos) &&
    Array.isArray(d.proyectos) &&
    d.proyectos.every(esProyecto) &&
    Array.isArray(d.actividad) &&
    d.actividad.every(esActividad)
  );
}

export function conteosWeb(conteo: ConteoApi): Record<Severidad, number> {
  return { critica: conteo["crítica"], alta: conteo.alta, media: conteo.media, baja: conteo.baja };
}

const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

type Partes = { anio: number; mes: number; dia: number; hora: string; minuto: string };

function partes(fecha: Date, zona: string): Partes {
  const formato = new Intl.DateTimeFormat("en-US", {
    timeZone: zona,
    year: "numeric",
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  });
  const valor = (tipo: string) => formato.formatToParts(fecha).find((p) => p.type === tipo)?.value ?? "0";
  return {
    anio: Number(valor("year")),
    mes: Number(valor("month")),
    dia: Number(valor("day")),
    hora: valor("hour").padStart(2, "0"),
    minuto: valor("minute").padStart(2, "0"),
  };
}

function mismoDia(a: Partes, b: Partes) {
  return a.anio === b.anio && a.mes === b.mes && a.dia === b.dia;
}

/**
 * «hace un momento» · «hace 12 min» · «hace 2 h» (mismo día) · «ayer, 18:41» · «26 oct, 20:00»
 * (con el año si no es el actual). La hora es la de la Ciudad de México, como la cuota.
 */
export function fechaRelativa(iso: string, ahora: Date = new Date(), zona = "America/Mexico_City"): string {
  const fecha = new Date(iso);
  if (Number.isNaN(fecha.getTime())) return "sin fecha";
  const minutos = Math.floor((ahora.getTime() - fecha.getTime()) / 60_000);
  const f = partes(fecha, zona);
  const hoy = partes(ahora, zona);
  if (minutos < 1) return "hace un momento";
  if (minutos < 60) return `hace ${minutos} min`;
  if (mismoDia(f, hoy)) return `hace ${Math.floor(minutos / 60)} h`;
  const ayer = partes(new Date(ahora.getTime() - 86_400_000), zona);
  if (mismoDia(f, ayer)) return `ayer, ${f.hora}:${f.minuto}`;
  const anio = f.anio === hoy.anio ? "" : ` ${f.anio}`;
  return `${f.dia} ${MESES[f.mes - 1]}${anio}, ${f.hora}:${f.minuto}`;
}

/** «4 proyectos · último análisis hace 12 min». */
export function textoSubtitulo(datos: DatosInicio, ahora: Date = new Date()): string {
  const n = datos.total_proyectos;
  const proyectos = `${n} ${n === 1 ? "proyecto" : "proyectos"}`;
  if (!datos.ultimo_analisis_en) return `${proyectos} · todavía sin análisis`;
  return `${proyectos} · último análisis ${fechaRelativa(datos.ultimo_analisis_en, ahora)}`;
}
