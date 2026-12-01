'use client';

// Vista para imprimir y guardar como PDF el reporte de análisis (SP9-A02.3, RF-26).
// Sin barra superior ni botones al imprimir (@media print).
// Conforme a los tokens de diseño de Sentinels.

import { Suspense, useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams, useSearchParams } from 'next/navigation';
import { ChevronLeft, Download, FileSearch, Printer, ShieldCheck } from 'lucide-react';
import { apiJson, ErrorApi } from '@/lib/api';
import { fechaAnalisis } from '@/lib/tablero';
import { obtenerReporte, descargarReporteJson, type Reporte } from '@/lib/reporte';
import { esperarServidor } from '@/lib/servidor-dormido';
import { EstadoServidorDespertando } from '@/components/sentinels/indicadores-estado';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Card } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { BadgeSeveridad, type Severidad } from '@/components/sentinels/badge-severidad';
import { Empty } from '@/components/sentinels/empty';
import { ProyectoNoDisponible } from '@/components/sentinels/proyecto-no-disponible';
import { PaginaApp } from '@/components/sentinels/pagina-app';

type EstadoReporte =
  | { tipo: 'cargando'; despertando?: boolean }
  | { tipo: 'sin-analisis' }
  | { tipo: 'ajeno' }
  | { tipo: 'error'; mensaje: string }
  | { tipo: 'listo'; reporte: Reporte };

function aNivelSeveridad(sev: string): Severidad {
  if (sev === 'crítica' || sev === 'critica') return 'critica';
  if (sev === 'alta') return 'alta';
  if (sev === 'media') return 'media';
  return 'baja';
}

function VistaReporteContenido() {
  const params = useParams();
  const searchParams = useSearchParams();
  const proyectoId = params.id as string;
  const aidParam = searchParams.get('aid');

  const [estado, setEstado] = useState<EstadoReporte>({ tipo: 'cargando' });

  const cargar = useCallback(async () => {
    try {
      // S042-P3 (l): a los 5 s avisa que el servidor despierta; a los 90 s queda «Reintentar»
      const datos = await esperarServidor(
        async (signal) => {
          let analisisId = aidParam;
          if (!analisisId) {
            const ultimo = (await apiJson(`/proyectos/${proyectoId}/analisis/ultimo`, {
              signal,
            })) as { analisis_id: string };
            analisisId = ultimo.analisis_id;
          }
          return obtenerReporte(proyectoId, analisisId);
        },
        {
          alTardar: () =>
            setEstado((actual) =>
              actual.tipo === 'cargando' ? { tipo: 'cargando', despertando: true } : actual,
            ),
        },
      );
      setEstado({ tipo: 'listo', reporte: datos });
    } catch (error) {
      if (error instanceof ErrorApi && error.status === 404 && /analizado/.test(error.message)) {
        setEstado({ tipo: 'sin-analisis' });
      } else if (error instanceof ErrorApi && error.status === 404) {
        setEstado({ tipo: 'ajeno' });
      } else {
        setEstado({
          tipo: 'error',
          mensaje: error instanceof Error ? error.message : 'No se pudo obtener el reporte.',
        });
      }
    }
  }, [proyectoId, aidParam]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  if (estado.tipo === 'ajeno') {
    return (
      <div className="min-h-screen bg-fondo font-sans text-texto">
        <PaginaApp ancho="tablero">
          <ProyectoNoDisponible />
        </PaginaApp>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-fondo font-sans text-texto">
      {/* Estilos específicos de impresión: oculta navegación y preserva fondos */}
      <style
        dangerouslySetInnerHTML={{
          __html: `
            @media print {
              header, footer, nav, .no-imprimir {
                display: none !important;
              }
              body {
                background: white !important;
                color: black !important;
              }
              .hoja-reporte {
                padding: 0 !important;
                margin: 0 !important;
                box-shadow: none !important;
                border: none !important;
              }
            }
          `,
        }}
      />

      <PaginaApp ancho="tablero" className="space-y-6 hoja-reporte">
        {/* Barra superior de acciones para pantalla (oculta al imprimir) */}
        <div className="no-imprimir flex flex-wrap items-center justify-between gap-4 border-b border-borde pb-4">
          <Link
            href={`/proyectos/${proyectoId}/analisis`}
            className="inline-flex items-center gap-1.5 text-meta text-marca hover:text-marca-hover"
          >
            <ChevronLeft aria-hidden="true" className="size-4" />
            Volver al tablero
          </Link>
          <div className="flex flex-wrap items-center gap-2">
            {estado.tipo === 'listo' ? (
              <>
                <Button
                  type="button"
                  variant="secundario"
                  size="sm"
                  onClick={() => descargarReporteJson(estado.reporte)}
                >
                  <Download aria-hidden="true" className="size-4" />
                  Descargar JSON
                </Button>
                <Button
                  type="button"
                  variant="primario"
                  size="sm"
                  onClick={() => window.print()}
                >
                  <Printer aria-hidden="true" className="size-4" />
                  Imprimir / Guardar como PDF
                </Button>
              </>
            ) : null}
          </div>
        </div>

        {estado.tipo === 'cargando' ? (
          <div className="space-y-4" aria-label="Cargando reporte" aria-live="polite">
            {estado.despertando ? <EstadoServidorDespertando /> : null}
            <Skeleton className="h-8 w-64" />
            <Skeleton className="h-4 w-96" />
            <Skeleton className="h-28 w-full rounded-xl" />
            <Skeleton className="h-64 w-full rounded-xl" />
          </div>
        ) : null}

        {estado.tipo === 'error' ? (
          <Alert estado="error">
            <AlertDescription>
              {estado.mensaje}
              <Button
                type="button"
                variant="secundario"
                size="sm"
                className="ml-3"
                onClick={() => {
                  setEstado({ tipo: 'cargando' });
                  void cargar();
                }}
              >
                Reintentar
              </Button>
            </AlertDescription>
          </Alert>
        ) : null}

        {estado.tipo === 'sin-analisis' ? (
          <Card>
            <Empty icono={FileSearch} titulo="Este proyecto todavía no se ha analizado.">
              Sube el código en la página del proyecto y presiona «Analizar».
            </Empty>
          </Card>
        ) : null}

        {estado.tipo === 'listo' ? (
          <DocumentoReporte reporte={estado.reporte} />
        ) : null}
      </PaginaApp>
    </div>
  );
}

export function DocumentoReporte({ reporte }: { reporte: Reporte }) {
  return (
    <article className="space-y-6" data-testid="documento-reporte">
      {/* Encabezado formal del reporte */}
      <header className="rounded-xl border border-borde bg-superficie p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-borde pb-4">
          <div>
            <div className="flex items-center gap-2 text-marca font-semibold">
              <ShieldCheck aria-hidden="true" className="size-5" />
              <span>Sentinels · Reporte de Análisis de Código</span>
            </div>
            <h1 className="mt-2 text-h1 font-bold text-texto">
              {reporte.proyecto.nombre}
            </h1>
            <p className="mt-1 text-meta text-texto-terciario">
              ID del proyecto: <span className="font-mono">{reporte.proyecto.id}</span>
            </p>
          </div>
          <div className="text-right max-sm:text-left">
            <p className="text-meta font-medium text-texto">
              Fecha:{' '}
              <span className="tabular-nums font-semibold">
                {fechaAnalisis(reporte.fecha)}
              </span>
            </p>
            <p className="mt-0.5 text-meta text-texto-terciario">
              Motor Sentinels:{' '}
              <span className="font-mono">{reporte.version_motor}</span>
            </p>
          </div>
        </div>

        {/* Resumen ejecutivo de conteos */}
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-5">
          <div className="rounded-lg border border-borde bg-superficie-suave p-3">
            <span className="block text-meta text-texto-terciario">Total hallazgos</span>
            <span className="text-h2 font-bold tabular-nums text-texto" data-testid="total-hallazgos">
              {reporte.conteos.total}
            </span>
          </div>
          <div className="rounded-lg border border-borde bg-superficie-suave p-3">
            <div className="flex items-center justify-between">
              <span className="text-meta text-texto-terciario">Crítica</span>
              <BadgeSeveridad nivel="critica" />
            </div>
            <span className="mt-1 block text-h2 font-bold tabular-nums text-critica">
              {reporte.conteos.por_severidad.crítica ??
                reporte.conteos.por_severidad.critica ??
                0}
            </span>
          </div>
          <div className="rounded-lg border border-borde bg-superficie-suave p-3">
            <div className="flex items-center justify-between">
              <span className="text-meta text-texto-terciario">Alta</span>
              <BadgeSeveridad nivel="alta" />
            </div>
            <span className="mt-1 block text-h2 font-bold tabular-nums text-alta">
              {reporte.conteos.por_severidad.alta ?? 0}
            </span>
          </div>
          <div className="rounded-lg border border-borde bg-superficie-suave p-3">
            <div className="flex items-center justify-between">
              <span className="text-meta text-texto-terciario">Media</span>
              <BadgeSeveridad nivel="media" />
            </div>
            <span className="mt-1 block text-h2 font-bold tabular-nums text-media">
              {reporte.conteos.por_severidad.media ?? 0}
            </span>
          </div>
          <div className="rounded-lg border border-borde bg-superficie-suave p-3">
            <div className="flex items-center justify-between">
              <span className="text-meta text-texto-terciario">Baja</span>
              <BadgeSeveridad nivel="baja" />
            </div>
            <span className="mt-1 block text-h2 font-bold tabular-nums text-baja">
              {reporte.conteos.por_severidad.baja ?? 0}
            </span>
          </div>
        </div>

        {/* Reglas evaluadas */}
        <div>
          <p className="text-meta font-medium text-texto-terciario">
            Reglas evaluadas ({reporte.reglas_evaluadas.length}):
          </p>
          <div className="mt-1.5 flex flex-wrap gap-1.5 font-mono text-meta">
            {reporte.reglas_evaluadas.map((regla) => (
              <span
                key={regla}
                className="rounded border border-borde bg-superficie-suave px-2 py-0.5"
              >
                {regla}
              </span>
            ))}
          </div>
        </div>
      </header>

      {/* Listado completo de hallazgos */}
      <section aria-labelledby="seccion-hallazgos" className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 id="seccion-hallazgos" className="text-h2 font-semibold text-texto">
            Detalle de hallazgos ({reporte.hallazgos.length})
          </h2>
        </div>

        {reporte.hallazgos.length === 0 ? (
          <div className="rounded-xl border border-borde bg-superficie p-8 text-center text-texto-suave">
            Sin hallazgos reportados en este análisis.
          </div>
        ) : (
          <div className="overflow-hidden rounded-xl border border-borde bg-superficie">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-28">Severidad</TableHead>
                  <TableHead className="w-36">Regla / RF</TableHead>
                  <TableHead className="w-56">Archivo y línea</TableHead>
                  <TableHead>Descripción del problema</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {reporte.hallazgos.map((h) => (
                  <TableRow key={h.id} className="break-inside-avoid" data-testid="fila-hallazgo">
                    <TableCell>
                      <BadgeSeveridad nivel={aNivelSeveridad(h.severidad)} />
                    </TableCell>
                    <TableCell>
                      <span className="font-mono text-meta font-medium text-texto">
                        {h.regla}
                      </span>
                      {h.rf && h.rf !== h.regla ? (
                        <span className="block text-meta text-texto-terciario">{h.rf}</span>
                      ) : null}
                    </TableCell>
                    <TableCell className="font-mono text-meta">
                      <span className="text-texto">{h.archivo}</span>
                      <span className="text-texto-terciario">:{h.linea}</span>
                    </TableCell>
                    <TableCell className="text-cuerpo text-texto">
                      {h.mensaje}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        )}
      </section>

      {/* Pie de página del documento para impresión */}
      <footer className="border-t border-borde pt-4 text-center text-meta text-texto-terciario">
        Sentinels · ESCOM-IPN · Análisis generado el {fechaAnalisis(reporte.fecha)} ·
        Motor v{reporte.version_motor}
      </footer>
    </article>
  );
}

export default function VistaReportePage() {
  return (
    <Suspense fallback={<div className="min-h-screen bg-fondo" />}>
      <VistaReporteContenido />
    </Suspense>
  );
}
