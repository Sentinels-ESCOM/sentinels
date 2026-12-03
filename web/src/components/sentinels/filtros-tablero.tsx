"use client";

import { cn } from "@/lib/utils";
import { rutaVisible } from "@/lib/tablero";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Muescas, SEVERIDADES, type Severidad } from "@/components/sentinels/badge-severidad";
import { ETIQUETA_TIPO, type ConteoTipo } from "@/lib/tipos-problema";
import {
  esOrdenTablero,
  ORDEN_SEVERIDAD,
  type FiltrosTablero as Filtros,
  type OrdenTablero,
} from "@/lib/tablero";

// Barra de filtros del tablero (SP6-A15, diseño «Tablero de hallazgos · laptop» y «· teléfono»).
// Una sola barra: severidad (varias a la vez) y eje (uno o «Todos»); cada conteo es un botón con
// aria-pressed. En teléfono los conteos van en rejilla de 4 y los ejes como chips con su propio
// desplazamiento horizontal. Sin transición, igual que la tira de conteo (sistema.md §10).

const FOCO = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco";
const ACTIVO = "border-acento-fuerte bg-acento-suave";

export function FiltrosTablero({
  conteos,
  conteosTipo,
  total,
  totalFiltrado,
  mostrando,
  mostrarBotonQuitar,
  filtros,
  opcionesArchivos,
  opcionesReglas,
  busqueda,
  orden,
  onCambio,
  onBusqueda,
  onOrden,
  onQuitarFiltros,
}: {
  conteos: Record<Severidad, number>;
  conteosTipo: ConteoTipo[];
  total: number;
  totalFiltrado: number;
  mostrando: number;
  mostrarBotonQuitar: boolean;
  filtros: Filtros;
  opcionesArchivos: string[];
  opcionesReglas: string[];
  busqueda: string;
  orden: OrdenTablero;
  onCambio: (filtros: Filtros) => void;
  onBusqueda: (busqueda: string) => void;
  onOrden: (orden: OrdenTablero) => void;
  onQuitarFiltros: () => void;
}) {
  const alternar = (nivel: Severidad) =>
    onCambio({
      ...filtros,
      severidades: filtros.severidades.includes(nivel)
        ? filtros.severidades.filter((severidad) => severidad !== nivel)
        : [...filtros.severidades, nivel],
    });

  const opcionesTipo = [
    { tipo: null, texto: "Todos", total: totalFiltrado },
    ...conteosTipo.map((c) => ({ tipo: c.tipo, texto: ETIQUETA_TIPO[c.tipo], total: c.total })),
  ];

  return (
    <>
      {/* Laptop y tableta */}
      <div
        role="toolbar"
        aria-label="Filtros"
        className="hidden min-h-10 flex-wrap items-center gap-x-4 gap-y-1 rounded-xl border border-borde bg-superficie p-1 text-cuerpo tabular-nums md:flex"
      >
        <div role="group" aria-label="Severidad" className="flex flex-wrap gap-0.5">
          {ORDEN_SEVERIDAD.map((nivel) => {
            const activa = filtros.severidades.includes(nivel);
            const s = SEVERIDADES[nivel];
            return (
              <button
                key={nivel}
                type="button"
                aria-pressed={activa}
                onClick={() => alternar(nivel)}
                className={cn(
                  "inline-flex h-8 items-center gap-1.5 rounded-lg border px-2.5 text-texto",
                  FOCO,
                  activa ? ACTIVO : "border-transparent hover:bg-superficie-suave",
                )}
              >
                <Muescas nivel={nivel} className={s.color} />
                <strong className={cn("font-semibold", s.color)}>{conteos[nivel]}</strong>
                {s.texto}
              </button>
            );
          })}
        </div>
        <span aria-hidden="true" className="h-6 w-px bg-borde" />
        <div role="group" aria-label="Eje" className="flex flex-wrap gap-0.5">
          {opcionesTipo.map((op) => {
            const activa = filtros.eje === op.tipo;
            return (
              <button
                key={op.texto}
                type="button"
                aria-pressed={activa}
                onClick={() => onCambio({ ...filtros, eje: op.tipo })}
                className={cn(
                  "inline-flex h-8 items-center gap-1 rounded-lg border px-2.5 text-texto",
                  FOCO,
                  activa ? cn(ACTIVO, "font-medium") : "border-transparent hover:bg-superficie-suave",
                )}
              >
                <strong className="font-semibold">{op.total}</strong> {op.texto}
              </button>
            );
          })}
        </div>
        <span className="ml-auto px-3 text-meta text-texto-terciario" aria-live="polite">
          Mostrando {mostrando} de {total}
        </span>
      </div>

      {/* Teléfono */}
      <div className="space-y-3 md:hidden">
        <div
          role="group"
          aria-label="Severidad"
          className="grid grid-cols-4 gap-1 rounded-xl border border-borde bg-superficie p-1 tabular-nums"
        >
          {ORDEN_SEVERIDAD.map((nivel) => {
            const activa = filtros.severidades.includes(nivel);
            const s = SEVERIDADES[nivel];
            return (
              <button
                key={nivel}
                type="button"
                aria-pressed={activa}
                onClick={() => alternar(nivel)}
                className={cn(
                  "flex h-13 min-w-0 flex-col items-center justify-center gap-0.5 rounded-lg border text-texto",
                  FOCO,
                  activa ? ACTIVO : "border-transparent",
                )}
              >
                <strong className={cn("text-h3 font-semibold", s.color)}>{conteos[nivel]}</strong>
                <span className="text-meta">{s.texto}</span>
              </button>
            );
          })}
        </div>
        <div
          role="group"
          aria-label="Eje"
          className="flex min-w-0 gap-1 overflow-x-auto tabular-nums"
        >
          {opcionesTipo.map((op) => {
            const activa = filtros.eje === op.tipo;
            return (
              <button
                key={op.texto}
                type="button"
                aria-pressed={activa}
                onClick={() => onCambio({ ...filtros, eje: op.tipo })}
                className={cn(
                  "h-9 flex-none rounded-full border px-3 text-texto",
                  FOCO,
                  activa ? cn(ACTIVO, "font-medium") : "border-borde bg-superficie",
                )}
              >
                {op.texto} {op.total}
              </button>
            );
          })}
        </div>
      </div>
      <div className="grid min-w-0 grid-cols-2 gap-3 sm:grid-cols-4">
        <label className="grid min-w-0 gap-1 text-meta font-medium text-texto-secundario">
          Buscar
          <Input
            type="search"
            aria-label="Buscar por mensaje o archivo"
            placeholder="Mensaje o archivo"
            value={busqueda}
            onChange={(evento) => onBusqueda(evento.currentTarget.value)}
          />
        </label>
        <label className="grid min-w-0 gap-1 text-meta font-medium text-texto-secundario">
          Ordenar por
          <select
            aria-label="Ordenar hallazgos"
            className={cn(
              "h-9 min-w-0 w-full truncate rounded-md border border-borde-control bg-superficie px-3 text-cuerpo text-texto",
              FOCO,
            )}
            value={orden}
            onChange={(evento) => {
              const valor = evento.currentTarget.value;
              if (esOrdenTablero(valor)) onOrden(valor);
            }}
          >
            <option value="severidad">Severidad</option>
            <option value="archivo">Archivo</option>
            <option value="linea">Línea</option>
          </select>
        </label>
        <label className="grid min-w-0 gap-1 text-meta font-medium text-texto-secundario">
          Archivo
          <select
            aria-label="Filtrar por archivo"
            className={cn(
              "h-9 min-w-0 w-full truncate rounded-md border border-borde-control bg-superficie px-3 text-cuerpo text-texto",
              FOCO,
            )}
            value={filtros.archivo ?? ""}
            onChange={(evento) =>
              onCambio({
                ...filtros,
                archivo: evento.currentTarget.value || null,
              })
            }
          >
            <option value="">Todos los archivos</option>
            {opcionesArchivos.map((archivo) => (
              <option key={archivo} value={archivo}>
                {rutaVisible(archivo)}
              </option>
            ))}
          </select>
        </label>
        <label className="grid min-w-0 gap-1 text-meta font-medium text-texto-secundario">
          Regla
          <select
            aria-label="Filtrar por regla"
            className={cn(
              "h-9 min-w-0 w-full truncate rounded-md border border-borde-control bg-superficie px-3 text-cuerpo text-texto",
              FOCO,
            )}
            value={filtros.regla ?? ""}
            onChange={(evento) =>
              onCambio({
                ...filtros,
                regla: evento.currentTarget.value || null,
              })
            }
          >
            <option value="">Todas las reglas</option>
            {opcionesReglas.map((regla) => (
              <option key={regla} value={regla}>
                {regla}
              </option>
            ))}
          </select>
        </label>
        {mostrarBotonQuitar ? (
          <Button
            type="button"
            variant="fantasma"
            size="sm"
            className="h-9 self-end"
            onClick={onQuitarFiltros}
          >
            Quitar filtros
          </Button>
        ) : null}
      </div>
    </>
  );
}
