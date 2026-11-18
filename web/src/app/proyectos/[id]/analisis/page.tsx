'use client';

// Tablero de hallazgos (SP4-A04, RF-25, RN-06) con el detalle del hallazgo de A11 (Jorge).
// Escrito en la S016 sobre los componentes de A23: tokens, sin colores a mano ni `dark:`.
// Con la API apagada o sin análisis muestra un mensaje; nunca datos de ejemplo.
// SP5-A05: conteo y filtro por tipo de problema (buenas prácticas · seguridad) y por RF con su
// nombre; la lista muestra el mensaje y el tipo. El mensaje se pinta tal como lo da la API (un
// secreto RF-15 ya viene enmascarado; la web no lo reconstruye ni lo vuelve a tapar).
// SP6-A15: rediseño de Luis (design/pantallas/sp06, «Tablero de hallazgos · laptop» y
// «· teléfono»): una sola barra de filtros, tabla con anchos fijos y paginada, detalle de 400 px
// con ListaDetalle (A12); en teléfono tarjetas y el detalle a pantalla completa.
// SP7-A20: `#hallazgo-<id>` abre ese hallazgo al cargar; es a donde regresa la aceptación de IA.
// SP8-A20: si la API tarda más de 5 s, avisa que el servidor despierta; a los 90 s, «Reintentar».

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { ChevronLeft, Download, FileSearch, LoaderCircle, Printer } from 'lucide-react';
import { apiJson, ErrorApi } from '@/lib/api';
import type { Hallazgo } from '@/lib/tipos-hallazgo';
import { contarPorTipo, ETIQUETA_TIPO, nombreRf, type TipoProblema } from '@/lib/tipos-problema';
import {
  contarPorSeveridad,
  fechaAnalisis,
  filtrarHallazgos,
  ordenarPorSeveridad,
} from '@/lib/tablero';
import { hallazgoDesdeHash } from '@/lib/navegacion';
import { esperarServidor } from '@/lib/servidor-dormido';
import { resolverEstadoError, type EstadoErrorResuelto } from '@/lib/estado-api';
import { descargarReporteJson, obtenerReporte } from '@/lib/reporte';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Table, TableBody, TableCell, TableRow } from '@/components/ui/table';
import type { Severidad } from '@/components/sentinels/badge-severidad';
import { Empty } from '@/components/sentinels/empty';
import { DetalleHallazgo } from '@/components/sentinels/detalle-hallazgo';
import { ExplicacionHallazgo } from '@/components/sentinels/explicacion-hallazgo';
import { ProyectoNoDisponible } from '@/components/sentinels/proyecto-no-disponible';
import {
  EstadoError,
  EstadoProcesando,
  EstadoServidorDespertando,
} from '@/components/sentinels/indicadores-estado';
import { ResumenDiagnostico } from '@/components/sentinels/resumen-diagnostico';
import { PaginaApp } from '@/components/sentinels/pagina-app';
import { ListaDetalle } from '@/components/sentinels/lista-detalle';
import { FiltrosTablero } from '@/components/sentinels/filtros-tablero';
import { TablaHallazgos, TarjetasHallazgos } from '@/components/sentinels/hallazgos-tablero';

export interface Analisis {
  analisis_id: string;
  total: number;
  por_severidad: Record<string, number>;
  por_regla: Record<string, number>;
  reglas_evaluadas: string[];
  version_motor: string;
  creado_en: string;
  hallazgos: Hallazgo[];
}

type Estado =
  | { tipo: 'cargando'; despertando?: boolean }
  | { tipo: 'sin-analisis' }
  | { tipo: 'ajeno' }
  | { tipo: 'error'; mensaje: string }
  | { tipo: 'listo'; analisis: Analisis };

// SP8-A18: «Analizar código» en curso, terminado o cortado. Subir y revisar ya pasaron (en la
// página del proyecto); aquí van «Analizando N archivos» y «Listo». N sale de los archivos reales.
type ProcesoAnalisis = {
  etapa: 'analizando' | 'listo';
  totalArchivos: number | null;
  error: EstadoErrorResuelto | null;
};

async function contarAnalizables(proyectoId: string): Promise<number | null> {
  try {
    const datos = (await apiJson(`/proyectos/${proyectoId}/archivos`)) as {
      archivos?: { analizable?: boolean }[];
    };
    return Array.isArray(datos?.archivos) ? datos.archivos.filter((a) => a.analizable).length : null;
  } catch {
    return null;
  }
}

// Columna del detalle a 400 px (diseño); ListaDetalle ya pone minmax(0, …) y una columna en teléfono.
const COLUMNAS = 'gap-4 lg:grid-cols-[minmax(0,1fr)_400px]';
const ES_ESCRITORIO = '(min-width: 1024px)';

export default function TableroAnalisisPage() {
  const params = useParams();
  const proyectoId = params.id as string;

  const [estado, setEstado] = useState<Estado>({ tipo: 'cargando' });
  const [nombreProyecto, setNombreProyecto] = useState<string | null>(null);
  const [proceso, setProceso] = useState<ProcesoAnalisis | null>(null);
  const [exportandoJson, setExportandoJson] = useState(false);
  const analizando = proceso?.etapa === 'analizando' && proceso.error === null;
  const [filtro, setFiltro] = useState<Severidad[]>([]);
  const [filtroTipo, setFiltroTipo] = useState<TipoProblema | null>(null);
  const [seleccionado, setSeleccionado] = useState<Hallazgo | null>(null);
  const scrollAntes = useRef(0);
  const hashAtendido = useRef(false);

  const cargar = useCallback(async () => {
    try {
      const datos = (await esperarServidor(
        (signal) => apiJson(`/proyectos/${proyectoId}/analisis/ultimo`, { signal }),
        // Solo en la primera carga: al recargar tras «Analizar» la lista ya visible no se esconde
        {
          alTardar: () =>
            setEstado((actual) =>
              actual.tipo === 'cargando' ? { tipo: 'cargando', despertando: true } : actual,
            ),
        },
      )) as Analisis;
      setEstado({ tipo: 'listo', analisis: datos });
    } catch (error) {
      if (error instanceof ErrorApi && error.status === 404 && /analizado/.test(error.message)) {
        setEstado({ tipo: 'sin-analisis' });
      } else if (error instanceof ErrorApi && error.status === 404) {
        // Cualquier otro 404 es un proyecto que no existe o es de otra cuenta (SP5-A17.2)
        setEstado({ tipo: 'ajeno' });
      } else {
        setEstado({
          tipo: 'error',
          mensaje: error instanceof Error ? error.message : 'No se pudo leer el análisis.',
        });
      }
    }
  }, [proyectoId]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  // Una sola vez, cuando ya llegó el análisis: si el hash nombra un hallazgo que existe, se abre.
  useEffect(() => {
    if (estado.tipo !== 'listo' || hashAtendido.current) return;
    hashAtendido.current = true;
    const id = hallazgoDesdeHash(window.location.hash);
    const hallazgo = id ? estado.analisis.hallazgos.find((h) => h.id === id) : undefined;
    if (hallazgo) setSeleccionado(hallazgo);
  }, [estado]);

  // El nombre solo adorna el enlace de regreso; si no llega, el enlace dice «Volver al proyecto».
  useEffect(() => {
    apiJson('/proyectos')
      .then((data) => {
        const lista = (Array.isArray(data) ? data : (data as { proyectos?: unknown }).proyectos) as
          | { id: string; nombre: string }[]
          | undefined;
        setNombreProyecto(lista?.find((p) => p.id === proyectoId)?.nombre ?? null);
      })
      .catch(() => setNombreProyecto(null));
  }, [proyectoId]);

  const analizar = async () => {
    setSeleccionado(null);
    setProceso({ etapa: 'analizando', totalArchivos: null, error: null });
    const totalArchivos = await contarAnalizables(proyectoId);
    setProceso({ etapa: 'analizando', totalArchivos, error: null });
    try {
      await apiJson(`/proyectos/${proyectoId}/analisis`, { method: 'POST' });
      await cargar();
      setProceso({ etapa: 'listo', totalArchivos, error: null });
    } catch (error) {
      // La etapa se queda a la vista para saber dónde se cortó (A18.2)
      setProceso({ etapa: 'analizando', totalArchivos, error: resolverEstadoError(error) });
    }
  };

  const exportarJson = async () => {
    if (!analisis) return;
    setExportandoJson(true);
    try {
      const reporte = await obtenerReporte(proyectoId, analisis.analisis_id);
      descargarReporteJson(reporte, nombreProyecto ?? undefined);
    } catch (error) {
      setEstado({
        tipo: 'error',
        mensaje: error instanceof Error ? error.message : 'No se pudo exportar el reporte en JSON.',
      });
    } finally {
      setExportandoJson(false);
    }
  };

  // En teléfono y tableta el detalle ocupa la pantalla; al volver se regresa a donde estaba la lista.
  const seleccionar = (h: Hallazgo) => {
    setSeleccionado(h);
    if (!window.matchMedia(ES_ESCRITORIO).matches) {
      scrollAntes.current = window.scrollY;
      window.scrollTo({ top: 0 });
    }
  };

  const volver = () => {
    setSeleccionado(null);
    requestAnimationFrame(() => window.scrollTo({ top: scrollAntes.current }));
  };

  const analisis = estado.tipo === 'listo' ? estado.analisis : null;
  const ordenados = useMemo(
    () => (analisis ? ordenarPorSeveridad(analisis.hallazgos) : []),
    [analisis],
  );
  const visibles = useMemo(
    () => filtrarHallazgos(ordenados, filtro, filtroTipo),
    [ordenados, filtro, filtroTipo],
  );

  // Sobre la lista completa, no la filtrada: con un solo filtro elegido, el número de renglones
  // es igual a su conteo (RF-25).
  const conteos = useMemo(() => contarPorSeveridad(ordenados), [ordenados]);
  const conteosTipo = useMemo(() => contarPorTipo(ordenados), [ordenados]);

  if (estado.tipo === 'ajeno') {
    return (
      <div className="min-h-screen bg-fondo font-sans text-texto">
        <PaginaApp ancho="tablero">
          <ProyectoNoDisponible />
        </PaginaApp>
      </div>
    );
  }

  // «Analizar» solo cuando la API ya confirmó el proyecto (con o sin análisis), nunca mientras carga
  const puedeAnalizar = estado.tipo === 'listo' || estado.tipo === 'sin-analisis';
  // Con un hallazgo abierto, fuera de escritorio solo se ve su detalle
  const ocultarEnMovil = seleccionado ? 'hidden lg:block' : undefined;
  // La key reinicia la página de la tabla y el «Ver más» cuando cambia el filtro o el análisis
  const claveLista = `${analisis?.analisis_id}|${filtro.join(',')}|${filtroTipo}`;

  return (
    <div className="min-h-screen bg-fondo font-sans text-texto">
      <PaginaApp ancho="tablero" className="space-y-4">
        <div className={cn('flex flex-wrap items-end gap-4', ocultarEnMovil)}>
          <div className="min-w-0 flex-[1_1_480px]">
            <Link
              href={`/proyectos/${proyectoId}`}
              className="inline-flex items-center gap-1 text-meta text-marca hover:text-marca-hover"
            >
              <ChevronLeft aria-hidden="true" className="size-3.5" />
              {nombreProyecto ?? 'Volver al proyecto'}
            </Link>
            <h1 className="mt-1 text-h1 font-semibold text-marca">Tablero de hallazgos</h1>
            {analisis ? (
              <p className="mt-0.5 text-meta text-texto-terciario tabular-nums">
                Análisis del {fechaAnalisis(analisis.creado_en)} ·{' '}
                {analisis.reglas_evaluadas.length} reglas evaluadas · motor{' '}
                <span className="font-mono">{analisis.version_motor}</span>
              </p>
            ) : null}
          </div>
          {puedeAnalizar ? (
            <div className="flex flex-wrap items-center gap-2 max-sm:w-full">
              {analisis ? (
                <>
                  <Button
                    type="button"
                    variant="secundario"
                    className="max-sm:flex-1"
                    onClick={exportarJson}
                    disabled={exportandoJson || analizando}
                    aria-busy={exportandoJson}
                  >
                    {exportandoJson ? (
                      <LoaderCircle aria-hidden className="size-4 motion-safe:animate-spin" />
                    ) : (
                      <Download aria-hidden="true" className="size-4" />
                    )}
                    Exportar JSON
                  </Button>
                  <Button
                    variant="secundario"
                    className="max-sm:flex-1"
                    asChild
                  >
                    <Link href={`/proyectos/${proyectoId}/reporte?aid=${analisis.analisis_id}`}>
                      <Printer aria-hidden="true" className="size-4" />
                      Exportar PDF
                    </Link>
                  </Button>
                </>
              ) : null}
              <Button
                type="button"
                variant="primario"
                className="max-sm:h-11 max-sm:flex-1"
                onClick={analizar}
                disabled={analizando}
                aria-busy={analizando}
              >
                {analizando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
                Analizar código
              </Button>
            </div>
          ) : null}
        </div>

        {proceso ? (
          <div className={cn('space-y-3 rounded-md border border-borde bg-superficie p-4', ocultarEnMovil)}>
            <EstadoProcesando etapa={proceso.etapa} totalArchivos={proceso.totalArchivos} />
            {proceso.error ? (
              <EstadoError error={proceso.error} onAccion={() => void analizar()} proyectoId={proyectoId} />
            ) : null}
          </div>
        ) : null}

        {estado.tipo === 'cargando' ? (
          <div className="space-y-4" aria-label="Cargando análisis" aria-live="polite">
            {estado.despertando ? <EstadoServidorDespertando /> : null}
            <Skeleton className="h-10 w-full rounded-xl" />
            <ListaDetalle
              className={COLUMNAS}
              lista={
                <Card className="bg-superficie border-borde">
                  <CardContent className="space-y-3 pt-6">
                    <Skeleton className="h-8 w-full" />
                    {[1, 2, 3, 4, 5].map((i) => (
                      <Skeleton key={i} className="h-10 w-full" />
                    ))}
                  </CardContent>
                </Card>
              }
              detalle={
                <Card className="hidden bg-superficie border-borde lg:flex">
                  <CardHeader>
                    <Skeleton className="h-6 w-36" />
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <Skeleton className="h-4 w-3/4" />
                    <Skeleton className="h-20 w-full" />
                    <Skeleton className="h-16 w-full" />
                  </CardContent>
                </Card>
              }
            />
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

        {analisis ? (
          <div className="space-y-4 animar-aparicion">
            <div className={cn('space-y-4', ocultarEnMovil)}>
              <ResumenDiagnostico
                proyectoId={proyectoId}
                analisisId={analisis.analisis_id}
                hallazgos={analisis.hallazgos}
                onSeleccionar={seleccionar}
              />
              <FiltrosTablero
                conteos={conteos}
                conteosTipo={conteosTipo}
                total={ordenados.length}
                mostrando={visibles.length}
                severidades={filtro}
                tipo={filtroTipo}
                onSeveridades={setFiltro}
                onTipo={setFiltroTipo}
              />
            </div>

            <ListaDetalle
              className={COLUMNAS}
              lista={
                <div className={ocultarEnMovil}>
                  {visibles.length === 0 ? (
                    <p className="rounded-xl border border-borde bg-superficie p-6 text-cuerpo text-texto-suave">
                      Sin hallazgos con este filtro.
                    </p>
                  ) : (
                    <>
                      <TablaHallazgos
                        key={claveLista}
                        className="hidden md:block"
                        hallazgos={visibles}
                        seleccionado={seleccionado}
                        onSeleccionar={seleccionar}
                      />
                      <TarjetasHallazgos
                        key={`m|${claveLista}`}
                        className="md:hidden"
                        hallazgos={visibles}
                        onSeleccionar={seleccionar}
                      />
                    </>
                  )}
                </div>
              }
              detalle={
                <div className={cn('space-y-4', !seleccionado && 'hidden lg:block')}>
                  {seleccionado ? (
                    <>
                      <Button
                        type="button"
                        variant="fantasma"
                        className="-ml-3 lg:hidden"
                        onClick={volver}
                      >
                        <ChevronLeft aria-hidden="true" />
                        Volver al tablero
                      </Button>
                      <DetalleHallazgo proyectoId={proyectoId} hallazgo={seleccionado} />
                      <ExplicacionHallazgo
                        key={seleccionado.id}
                        proyectoId={proyectoId}
                        hallazgo={seleccionado}
                      />
                    </>
                  ) : (
                    <>
                      <Card>
                        <CardHeader>
                          <CardTitle>Por tipo de problema</CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-4">
                          {conteosTipo.map((c) => (
                            <div key={c.tipo}>
                              <div className="flex items-baseline justify-between border-b border-borde pb-1">
                                <span className="text-cuerpo font-semibold">
                                  {ETIQUETA_TIPO[c.tipo]}
                                </span>
                                <span className="font-semibold tabular-nums">{c.total}</span>
                              </div>
                              {c.porRf.length === 0 ? (
                                <p className="mt-1 text-meta text-texto-suave">Sin hallazgos.</p>
                              ) : (
                                <ul className="mt-1 space-y-0.5">
                                  {c.porRf.map((r) => (
                                    <li
                                      key={r.rf}
                                      className="flex justify-between gap-3 text-meta"
                                    >
                                      <span>{nombreRf(r.rf)}</span>
                                      <span className="tabular-nums">{r.total}</span>
                                    </li>
                                  ))}
                                </ul>
                              )}
                            </div>
                          ))}
                        </CardContent>
                      </Card>
                      <Card>
                        <CardHeader>
                          <CardTitle>Por regla</CardTitle>
                        </CardHeader>
                        <CardContent>
                          <Table>
                            <TableBody>
                              {Object.entries(analisis.por_regla)
                                .sort((a, b) => b[1] - a[1])
                                .map(([regla, n]) => (
                                  <TableRow key={regla}>
                                    <TableCell className="font-mono text-meta">{regla}</TableCell>
                                    <TableCell className="text-right tabular-nums">{n}</TableCell>
                                  </TableRow>
                                ))}
                            </TableBody>
                          </Table>
                          <p className="mt-3 text-meta text-texto-suave">
                            Abre un hallazgo para ver su detalle y pedir la explicación con IA.
                          </p>
                        </CardContent>
                      </Card>
                    </>
                  )}
                </div>
              }
            />

            <details
              className={cn('rounded-md border border-borde bg-superficie p-4', ocultarEnMovil)}
            >
              <summary className="cursor-pointer text-cuerpo font-semibold">
                Reglas evaluadas ({analisis.reglas_evaluadas.length}) — lo que no está aquí no se
                evaluó (RN-06)
              </summary>
              <ul className="mt-3 grid gap-1 font-mono text-meta sm:grid-cols-2">
                {analisis.reglas_evaluadas.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            </details>
          </div>
        ) : null}
      </PaginaApp>
    </div>
  );
}
