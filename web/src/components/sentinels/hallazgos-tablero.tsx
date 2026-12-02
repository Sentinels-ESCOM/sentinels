"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { BadgeSeveridad } from "@/components/sentinels/badge-severidad";
import type { Hallazgo } from "@/lib/tipos-hallazgo";
import { ETIQUETA_TIPO, nombreRf, tipoDe } from "@/lib/tipos-problema";
import { A_SEVERIDAD, paginar, partirRuta, POR_PAGINA, rutaVisible } from "@/lib/tablero";

// Lista de hallazgos del tablero (SP6-A15). Laptop y tableta: tabla `table-fixed` con los anchos
// del diseño (Severidad 96 px · Archivo:línea 30 % · Hallazgo el resto · Regla 76 px · Tipo
// 132 px); todo lo que se corta lleva `title` con el texto completo. Teléfono: una tarjeta por
// hallazgo y «Ver n más». Quien la usa cambia la `key` al cambiar el filtro para volver al inicio.

const CONTENEDOR = "min-w-0 overflow-hidden rounded-xl border border-borde bg-superficie";

export function TablaHallazgos({
  hallazgos,
  seleccionado,
  onSeleccionar,
  className,
}: {
  hallazgos: Hallazgo[];
  seleccionado: Hallazgo | null;
  onSeleccionar: (hallazgo: Hallazgo) => void;
  className?: string;
}) {
  const [numero, setNumero] = useState(0);
  const pagina = paginar(hallazgos, numero);

  return (
    <section aria-label="Hallazgos" className={cn(CONTENEDOR, className)}>
      <Table className="table-fixed">
        <TableHeader>
          <TableRow>
            <TableHead width={96} aria-sort="descending">
              Severidad ↓
            </TableHead>
            <TableHead width="30%">Archivo:línea</TableHead>
            <TableHead>Hallazgo</TableHead>
            <TableHead width={76}>Regla</TableHead>
            <TableHead width={132}>Tipo</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {pagina.items.map((h) => {
            const { dir, base } = partirRuta(h.archivo);
            return (
              <TableRow
                key={h.id}
                data-state={seleccionado?.id === h.id ? "selected" : undefined}
                className="h-10 cursor-pointer"
                onClick={() => onSeleccionar(h)}
              >
                <TableCell>
                  <BadgeSeveridad nivel={A_SEVERIDAD[h.severidad]} />
                </TableCell>
                <TableCell truncado title={`${rutaVisible(h.archivo)}:${h.linea}`}>
                  {/* El botón da el foco con teclado; el clic en el renglón hace lo mismo. */}
                  <button
                    type="button"
                    className="block w-full truncate text-left font-mono text-codigo text-marca focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco"
                    onClick={(e) => {
                      e.stopPropagation();
                      onSeleccionar(h);
                    }}
                  >
                    <span className="text-texto-terciario">{dir}</span>
                    {base}
                    <span className="text-texto">:{h.linea}</span>
                  </button>
                </TableCell>
                <TableCell truncado title={h.mensaje}>
                  {h.mensaje}
                </TableCell>
                <TableCell truncado title={h.regla} className="font-mono text-codigo text-texto-secundario">
                  {h.regla}
                </TableCell>
                <TableCell truncado title={nombreRf(h.rf)} className="text-meta text-texto-secundario">
                  {ETIQUETA_TIPO[tipoDe(h)]}
                </TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
      <div className="flex h-10 items-center justify-between border-t border-borde px-3 text-meta text-texto-terciario tabular-nums">
        <span>
          {pagina.desde}–{pagina.hasta} de {pagina.total}
        </span>
        <div className="flex gap-1">
          <Button
            type="button"
            size="sm"
            disabled={pagina.numero === 0}
            onClick={() => setNumero(pagina.numero - 1)}
          >
            Anterior
          </Button>
          <Button
            type="button"
            size="sm"
            disabled={pagina.numero >= pagina.paginas - 1}
            onClick={() => setNumero(pagina.numero + 1)}
          >
            Siguiente
          </Button>
        </div>
      </div>
    </section>
  );
}

export function TarjetasHallazgos({
  hallazgos,
  onSeleccionar,
  className,
}: {
  hallazgos: Hallazgo[];
  onSeleccionar: (hallazgo: Hallazgo) => void;
  className?: string;
}) {
  const [cuantos, setCuantos] = useState(POR_PAGINA);
  const restantes = hallazgos.length - cuantos;

  return (
    <section aria-label="Hallazgos" className={cn(CONTENEDOR, className)}>
      <ul>
        {hallazgos.slice(0, cuantos).map((h) => (
          <li key={h.id} className="border-b border-borde last:border-b-0">
            <button
              type="button"
              onClick={() => onSeleccionar(h)}
              className="flex min-h-11 w-full flex-col gap-1 p-3 text-left text-texto focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-foco"
            >
              <span className="flex min-w-0 items-center gap-2">
                <BadgeSeveridad nivel={A_SEVERIDAD[h.severidad]} />
                <span className="truncate text-meta text-texto-secundario">{nombreRf(h.rf)}</span>
              </span>
              <span className="text-cuerpo [overflow-wrap:anywhere]">{h.mensaje}</span>
              <span className="font-mono text-meta text-marca [overflow-wrap:anywhere]">
                {rutaVisible(h.archivo)}:{h.linea}
              </span>
            </button>
          </li>
        ))}
      </ul>
      {restantes > 0 ? (
        <button
          type="button"
          onClick={() => setCuantos(cuantos + POR_PAGINA)}
          className="h-12 w-full border-t border-borde bg-superficie-suave font-medium text-marca focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-foco"
        >
          Ver {Math.min(POR_PAGINA, restantes)} más
        </button>
      ) : null}
    </section>
  );
}

/**
 * Lo que va en lugar de la lista cuando no hay renglones (S042-P3, T06.3). Si el análisis no
 * encontró nada, se dice eso; «Quitar filtros» solo tiene sentido cuando sí hay hallazgos y los
 * filtros o la búsqueda los esconden.
 */
export function ListaVaciaTablero({
  totalDelAnalisis,
  onQuitarFiltros,
}: {
  totalDelAnalisis: number;
  onQuitarFiltros: () => void;
}) {
  if (totalDelAnalisis === 0) {
    return (
      <Alert estado="info">
        <AlertDescription>
          <p>Este análisis no tiene hallazgos.</p>
          <p>Ninguna de las reglas evaluadas encontró algo que señalar en el código.</p>
        </AlertDescription>
      </Alert>
    );
  }
  return (
    <Alert estado="info">
      <AlertDescription className="gap-3">
        <p>Ningún hallazgo coincide con los filtros y la búsqueda.</p>
        <Button type="button" variant="secundario" size="sm" onClick={onQuitarFiltros}>
          Quitar filtros
        </Button>
      </AlertDescription>
    </Alert>
  );
}
