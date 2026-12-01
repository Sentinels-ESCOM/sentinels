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

import { HistorialAnalisis } from "@/components/sentinels/historial-analisis";
import { Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import Link from 'next/link';
import { useParams, usePathname, useRouter, useSearchParams } from 'next/navigation';
import { ChevronLeft, Download, LoaderCircle, Printer } from 'lucide-react';
import { apiJson } from '@/lib/api';
import {
  esAnalisisLegible,
  estadoDesdeErrorAnalisis,
  MENSAJE_ANALISIS_ILEGIBLE,
} from '@/lib/estado-analisis';
import type { Hallazgo } from '@/lib/tipos-hallazgo';
import { contarPorTipo, ETIQUETA_TIPO, nombreRf } from '@/lib/tipos-problema';
import {
  buscarHallazgos,
  contarPorSeveridad,
  consultaConEstadoTablero,
  fechaAnalisis,
  filtrarPorFiltrosTablero,
  limpiarFiltrosYBusqueda,
  leerEstadoTablero,
  ordenarHallazgos,
  type FiltrosTablero as EstadoFiltros,
  type EstadoTablero as ConsultaTablero,
  type OrdenTablero,
} from '@/lib/tablero';
import { hallazgoDesdeHash } from '@/lib/navegacion';
import { AVISO_SIN_CONTEXTO, proyectoSinContexto } from '@/lib/contexto-proyecto';
import { esperarServidor } from '@/lib/servidor-dormido';
import { resolverEstadoError, type EstadoErrorResuelto } from '@/lib/estado-api';
import { descargarReporteJson, obtenerReporte } from '@/lib/reporte';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Table, TableBody, TableCell, TableRow } from '@/components/ui/table';
import { motivoSinAnalizar, SinAnalisis } from '@/components/sentinels/sin-analisis';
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
import {
  ListaVaciaTablero,
  TablaHallazgos,
  TarjetasHallazgos,
} from '@/components/sentinels/hallazgos-tablero';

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

function ContenidoTableroAnalisisPage() {
  const params = useParams();
  const proyectoId = params.id as string;
  const pathname = usePathname();
  const router = useRouter();
  const searchParams = useSearchParams();

  const [estado, setEstado] = useState<Estado>({ tipo: 'cargando' });
  const [nombreProyecto, setNombreProyecto] = useState<string | null>(null);
  const [proceso, setProceso] = useState<ProcesoAnalisis | null>(null);
  const [exportandoJson, setExportandoJson] = useState(false);
  // S042-P3 (i): el fallo al exportar va en su propio aviso; el tablero ya cargado no se toca
  const [errorExportar, setErrorExportar] = useState<string | null>(null);
  // S042-P3 (e, T05.6): cuántos archivos se pueden analizar; null mientras no se sabe
  const [analizables, setAnalizables] = useState<number | null>(null);
  // S042-P3 (g, T05.3): true solo si la API confirma que el proyecto no tiene contexto
  const [sinContexto, setSinContexto] = useState(false);
  const analizando = proceso?.etapa === 'analizando' && proceso.error === null;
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
      )) as unknown;
      // S042-P3 (m): un 200 con otra forma no se pinta; queda el error normal con «Reintentar»
      if (!esAnalisisLegible(datos)) {
        setEstado({ tipo: 'error', mensaje: MENSAJE_ANALISIS_ILEGIBLE });
        return;
      }
      setEstado({ tipo: 'listo', analisis: datos as unknown as Analisis });
    } catch (error) {
      // 404 «sin análisis» o «ajeno» por código + texto (S036-P6); el resto, el mensaje de la API
      setEstado(estadoDesdeErrorAnalisis(error));
    }
  }, [proyectoId]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  useEffect(() => {
    let activo = true;
    void contarAnalizables(proyectoId).then((total) => {
      if (activo) setAnalizables(total);
    });
    // Si esta consulta falla no se muestra nada: el aviso es informativo y no rompe el tablero
    void proyectoSinContexto(proyectoId).then((vacio) => {
      if (activo) setSinContexto(vacio);
    });
    return () => {
      activo = false;
    };
  }, [proyectoId]);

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
    setAnalizables(totalArchivos);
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
    setErrorExportar(null);
    try {
      const reporte = await obtenerReporte(proyectoId, analisis.analisis_id);
      descargarReporteJson(reporte, nombreProyecto ?? undefined);
    } catch (error) {
      setErrorExportar(
        error instanceof Error && error.message
          ? `No se pudo exportar el reporte en JSON: ${error.message}`
          : 'No se pudo exportar el reporte en JSON.',
      );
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
  const consulta = searchParams.toString();
  const estadoTablero = useMemo(
    () => leerEstadoTablero(consulta, analisis?.hallazgos ?? []),
    [analisis?.hallazgos, consulta],
  );
  const [busquedaLocal, setBusquedaLocal] = useState(estadoTablero.busqueda);
  const busquedaLocalRef = useRef(estadoTablero.busqueda);
  const busquedasEmitidas = useRef(new Set<string>());
  const limpiezaPendiente = useRef(false);

  useEffect(() => {
    const busquedaURL = estadoTablero.busqueda;
    if (limpiezaPendiente.current) return;
    if (busquedasEmitidas.current.has(busquedaURL)) {
      busquedasEmitidas.current.delete(busquedaURL);
      return;
    }
    busquedaLocalRef.current = busquedaURL;
    setBusquedaLocal(busquedaURL);
  }, [estadoTablero.busqueda]);

  useEffect(() => {
    if (!limpiezaPendiente.current) return;
    const filtrosLimpios =
      estadoTablero.filtros.eje === null &&
      estadoTablero.filtros.severidades.length === 0 &&
      estadoTablero.filtros.archivo === null &&
      estadoTablero.filtros.regla === null;
    if (estadoTablero.busqueda === '' && filtrosLimpios) limpiezaPendiente.current = false;
  }, [estadoTablero]);

  useEffect(() => {
    const sincronizarDesdeHistorial = () => {
      const busquedaURL = new URL(window.location.href).searchParams.get('q') ?? '';
      busquedasEmitidas.current.clear();
      limpiezaPendiente.current = false;
      busquedaLocalRef.current = busquedaURL;
      setBusquedaLocal(busquedaURL);
    };
    window.addEventListener('popstate', sincronizarDesdeHistorial);
    return () => window.removeEventListener('popstate', sincronizarDesdeHistorial);
  }, []);

  const filtros = estadoTablero.filtros;
  const opcionesArchivos = useMemo(
    () =>
      [...new Set(analisis?.hallazgos.map((hallazgo) => hallazgo.archivo) ?? [])].sort((a, b) =>
        a.localeCompare(b),
      ),
    [analisis],
  );
  const opcionesReglas = useMemo(
    () =>
      [...new Set(analisis?.hallazgos.map((hallazgo) => hallazgo.regla) ?? [])].sort((a, b) =>
        a.localeCompare(b),
      ),
    [analisis],
  );
  const actualizarEstadoTablero = useCallback((nuevoEstado: ConsultaTablero) => {
    const consultaNueva = consultaConEstadoTablero(consulta, nuevoEstado);
    const destino = `${pathname}${consultaNueva ? `?${consultaNueva}` : ''}${window.location.hash}`;
    router.replace(destino, { scroll: false });
  }, [consulta, pathname, router]);
  const cambiarFiltros = (nuevosFiltros: EstadoFiltros) => {
    actualizarEstadoTablero({ ...estadoTablero, filtros: nuevosFiltros });
  };
  const cambiarBusqueda = (busqueda: string) => {
    busquedaLocalRef.current = busqueda;
    setBusquedaLocal(busqueda);
  };
  const cambiarOrden = (orden: OrdenTablero) => {
    actualizarEstadoTablero({ ...estadoTablero, orden });
  };
  const quitarFiltros = () => {
    limpiezaPendiente.current =
      estadoTablero.busqueda !== '' ||
      estadoTablero.filtros.eje !== null ||
      estadoTablero.filtros.severidades.length > 0 ||
      estadoTablero.filtros.archivo !== null ||
      estadoTablero.filtros.regla !== null;
    busquedaLocalRef.current = '';
    setBusquedaLocal('');
    actualizarEstadoTablero(limpiarFiltrosYBusqueda(estadoTablero));
  };
  useEffect(() => {
    if (limpiezaPendiente.current) return;
    if (busquedaLocal === estadoTablero.busqueda) return;
    const temporizador = window.setTimeout(() => {
      const busquedaPendiente = busquedaLocalRef.current;
      if (busquedaPendiente === estadoTablero.busqueda) return;
      busquedasEmitidas.current.add(busquedaPendiente);
      actualizarEstadoTablero({ ...estadoTablero, busqueda: busquedaPendiente });
    }, 275);
    return () => window.clearTimeout(temporizador);
  }, [actualizarEstadoTablero, busquedaLocal, estadoTablero]);

  const hallazgosDelAnalisis = analisis?.hallazgos;
  const hallazgosCompletos = useMemo(
    () => hallazgosDelAnalisis ?? [],
    [hallazgosDelAnalisis],
  );
  const filtrados = useMemo(
    () => filtrarPorFiltrosTablero(hallazgosCompletos, filtros),
    [hallazgosCompletos, filtros],
  );
  const coincidentes = useMemo(
    () => buscarHallazgos(filtrados, busquedaLocal),
    [busquedaLocal, filtrados],
  );
  const visibles = useMemo(
    () => ordenarHallazgos(coincidentes, estadoTablero.orden),
    [coincidentes, estadoTablero.orden],
  );

  const conteos = useMemo(() => contarPorSeveridad(visibles), [visibles]);
  const conteosTipo = useMemo(() => contarPorTipo(visibles), [visibles]);

  if (estado.tipo === 'ajeno') {
    return (
      <main className="min-h-screen bg-fondo font-sans text-texto">
        <PaginaApp ancho="tablero">
          <ProyectoNoDisponible />
        </PaginaApp>
      </main>
    );
  }

  // «Analizar» solo cuando la API ya confirmó el proyecto (con o sin análisis), nunca mientras carga
  const puedeAnalizar = estado.tipo === 'listo' || estado.tipo === 'sin-analisis';
  const sinCodigo = motivoSinAnalizar(analizables);
  // Con un hallazgo abierto, fuera de escritorio solo se ve su detalle
  const ocultarEnMovil = seleccionado ? 'hidden lg:block' : undefined;
  // La key reinicia la página de la tabla y el «Ver más» cuando cambia el filtro o el análisis
  const claveLista = `${analisis?.analisis_id}|${JSON.stringify({
    ...estadoTablero,
    busqueda: busquedaLocal,
  })}`;

  // SP9-A21: <main> y no <div>: Lighthouse marcaba «landmark-one-main» (la única falla, 98 → 100)
  return (
    <main className="min-h-screen bg-fondo font-sans text-texto">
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
          <div className="mt-6">
            <HistorialAnalisis proyectoId={proyectoId} />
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
                disabled={analizando || sinCodigo !== null}
                aria-busy={analizando}
                aria-describedby={sinCodigo ? 'motivo-sin-codigo' : undefined}
              >
                {analizando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
                Analizar código
              </Button>
              {sinCodigo ? (
                <p id="motivo-sin-codigo" className="basis-full text-meta text-texto-secundario sm:text-right">
                  {sinCodigo}
                </p>
              ) : null}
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

        {errorExportar ? (
          <Alert estado="error" role="alert" className={ocultarEnMovil}>
            <AlertDescription className="gap-2">
              <p>{errorExportar}</p>
              <Button type="button" variant="secundario" size="sm" onClick={() => setErrorExportar(null)}>
                Cerrar
              </Button>
            </AlertDescription>
          </Alert>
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
          <SinAnalisis proyectoId={proyectoId} hayCodigo={analizables === null ? null : analizables > 0} />
        ) : null}

        {analisis ? (
          <div className="space-y-4 animar-aparicion">
            <div className={cn('space-y-4', ocultarEnMovil)}>
              {sinContexto ? (
                <Alert estado="info" role="status">
                  <AlertDescription>{AVISO_SIN_CONTEXTO}</AlertDescription>
                </Alert>
              ) : null}
              <ResumenDiagnostico
                proyectoId={proyectoId}
                analisisId={analisis.analisis_id}
                hallazgos={analisis.hallazgos}
                onSeleccionar={seleccionar}
              />
              <FiltrosTablero
                conteos={conteos}
                conteosTipo={conteosTipo}
                total={analisis.hallazgos.length}
                totalFiltrado={visibles.length}
                mostrando={visibles.length}
                mostrarBotonQuitar={visibles.length > 0}
                filtros={filtros}
                opcionesArchivos={opcionesArchivos}
                opcionesReglas={opcionesReglas}
                busqueda={busquedaLocal}
                orden={estadoTablero.orden}
                onCambio={cambiarFiltros}
                onBusqueda={cambiarBusqueda}
                onOrden={cambiarOrden}
                onQuitarFiltros={quitarFiltros}
              />
            </div>

            <ListaDetalle
              className={COLUMNAS}
              lista={
                <div className={ocultarEnMovil}>
                  {visibles.length === 0 ? (
                    <ListaVaciaTablero
                      totalDelAnalisis={analisis.hallazgos.length}
                      onQuitarFiltros={quitarFiltros}
                    />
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
                      {/* S042-P3 (h): con `key`, cada hallazgo estrena su detalle; sin ella las
                          alternativas pedidas para uno se quedaban a la vista en el siguiente */}
                      <DetalleHallazgo
                        key={`detalle-${seleccionado.id}`}
                        proyectoId={proyectoId}
                        hallazgo={seleccionado}
                      />
                      <ExplicacionHallazgo
                        key={`explicacion-${seleccionado.id}`}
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
    </main>
  );
}

export default function TableroAnalisisPage() {
  return (
    <Suspense fallback={<div className="min-h-dvh bg-fondo" />}>
      <ContenidoTableroAnalisisPage />
    </Suspense>
  );
}
