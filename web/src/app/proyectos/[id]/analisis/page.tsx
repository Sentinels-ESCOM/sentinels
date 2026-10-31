'use client';

// Tablero de hallazgos (SP4-A04, RF-25, RN-06) con el detalle del hallazgo de A11 (Jorge).
// Escrito en la S016 sobre los componentes de A23: tokens, sin colores a mano ni `dark:`.
// Con la API apagada o sin análisis muestra un mensaje; nunca datos de ejemplo.
// SP5-A05: conteo y filtro por tipo de problema (buenas prácticas · seguridad) y por RF con su
// nombre; la lista muestra el mensaje y el tipo. El mensaje se pinta tal como lo da la API (un
// secreto RF-15 ya viene enmascarado; la web no lo reconstruye ni lo vuelve a tapar).

import { useCallback, useEffect, useMemo, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { FileSearch } from 'lucide-react';
import { apiJson, ErrorApi } from '@/lib/api';
import type { Hallazgo } from '@/lib/tipos-hallazgo';
import {
  contarPorTipo,
  ETIQUETA_TIPO,
  nombreRf,
  tipoDe,
  type TipoProblema,
} from '@/lib/tipos-problema';
import { cn } from '@/lib/utils';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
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
import { TiraConteo } from '@/components/sentinels/tira-conteo';
import { Empty } from '@/components/sentinels/empty';
import { DetalleHallazgo } from '@/components/sentinels/detalle-hallazgo';
import { ExplicacionHallazgo } from '@/components/sentinels/explicacion-hallazgo';
import { ProyectoNoDisponible } from '@/components/sentinels/proyecto-no-disponible';
import { ResumenDiagnostico } from '@/components/sentinels/resumen-diagnostico';
import { PaginaApp } from '@/components/sentinels/pagina-app';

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

const A_BADGE: Record<Hallazgo['severidad'], Severidad> = {
  crítica: 'critica',
  alta: 'alta',
  media: 'media',
  baja: 'baja',
};

type Estado =
  | { tipo: 'cargando' }
  | { tipo: 'sin-analisis' }
  | { tipo: 'ajeno' }
  | { tipo: 'error'; mensaje: string }
  | { tipo: 'listo'; analisis: Analisis };

export default function TableroAnalisisPage() {
  const params = useParams();
  const proyectoId = params.id as string;

  const [estado, setEstado] = useState<Estado>({ tipo: 'cargando' });
  const [analizando, setAnalizando] = useState(false);
  const [errorAnalizar, setErrorAnalizar] = useState<string | null>(null);
  const [filtro, setFiltro] = useState<Severidad[]>([]);
  const [filtroTipo, setFiltroTipo] = useState<TipoProblema | null>(null);
  const [seleccionado, setSeleccionado] = useState<Hallazgo | null>(null);

  const cargar = useCallback(async () => {
    try {
      const datos = (await apiJson(`/proyectos/${proyectoId}/analisis/ultimo`)) as Analisis;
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

  const analizar = async () => {
    setAnalizando(true);
    setErrorAnalizar(null);
    setSeleccionado(null);
    try {
      await apiJson(`/proyectos/${proyectoId}/analisis`, { method: 'POST' });
      await cargar();
    } catch (error) {
      setErrorAnalizar(error instanceof Error ? error.message : 'No se pudo analizar el proyecto.');
    } finally {
      setAnalizando(false);
    }
  };

  const analisis = estado.tipo === 'listo' ? estado.analisis : null;
  const visibles = useMemo(() => {
    if (!analisis) return [];
    return analisis.hallazgos.filter(
      (h) =>
        (filtro.length === 0 || filtro.includes(A_BADGE[h.severidad])) &&
        (filtroTipo === null || tipoDe(h) === filtroTipo),
    );
  }, [analisis, filtro, filtroTipo]);

  // Sobre la lista completa, no la filtrada: con un tipo elegido y sin filtro de severidad, el
  // número de renglones es igual al conteo de ese tipo (RF-25).
  const conteosTipo = useMemo(
    () => (analisis ? contarPorTipo(analisis.hallazgos) : []),
    [analisis],
  );

  const conteos = {
    critica: analisis?.por_severidad['crítica'] ?? 0,
    alta: analisis?.por_severidad['alta'] ?? 0,
    media: analisis?.por_severidad['media'] ?? 0,
    baja: analisis?.por_severidad['baja'] ?? 0,
  };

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

  return (
    <div className="min-h-screen bg-fondo font-sans text-texto">
      <PaginaApp ancho="tablero">
        <div className="border-b border-borde pb-4">
          <Link
            href={`/proyectos/${proyectoId}`}
            className="text-meta font-medium text-marca hover:text-marca-hover"
          >
            ← Volver al proyecto
          </Link>
          <div className="mt-2 flex flex-col items-start justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <h1 className="text-h1 font-bold text-marca">Tablero de hallazgos</h1>
              <p className="text-meta text-texto-suave">
                Buenas prácticas (RF-07 a RF-12) y seguridad (RF-13 a RF-16) · cada hallazgo
                dice su tipo, su regla y su instrumento
              </p>
            </div>
            {puedeAnalizar ? (
              <Button
                type="button"
                variant="primario"
                onClick={analizar}
                disabled={analizando}
                aria-busy={analizando}
              >
                {analizando ? 'Analizando…' : 'Analizar'}
              </Button>
            ) : null}
          </div>
        </div>

        {errorAnalizar ? (
          <Alert estado="error">
            <AlertDescription>{errorAnalizar}</AlertDescription>
          </Alert>
        ) : null}

        {estado.tipo === 'cargando' ? (
          <div className="space-y-6" aria-label="Cargando análisis" aria-live="polite">
            {/* Esqueleto de tira de conteo */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {[1, 2, 3, 4].map((i) => (
                <Card key={i} className="p-4 bg-superficie border-borde">
                  <Skeleton className="h-4 w-1/2 mb-2" />
                  <Skeleton className="h-7 w-1/3" />
                </Card>
              ))}
            </div>

            {/* Esqueleto de tabla y detalle */}
            <div className="grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
              <Card className="min-w-0 bg-superficie border-borde">
                <CardHeader>
                  <Skeleton className="h-6 w-40" />
                </CardHeader>
                <CardContent className="space-y-3">
                  <Skeleton className="h-9 w-full" />
                  {[1, 2, 3, 4, 5].map((i) => (
                    <Skeleton key={i} className="h-8 w-full" />
                  ))}
                </CardContent>
              </Card>

              <Card className="min-w-0 bg-superficie border-borde">
                <CardHeader>
                  <Skeleton className="h-6 w-36" />
                </CardHeader>
                <CardContent className="space-y-4">
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-20 w-full" />
                  <Skeleton className="h-16 w-full" />
                </CardContent>
              </Card>
            </div>
          </div>
        ) : null}

        {estado.tipo === 'error' ? (
          <Alert estado="error">
            <AlertDescription>{estado.mensaje}</AlertDescription>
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
          <div className="space-y-6 animar-aparicion">
            <ResumenDiagnostico
              proyectoId={proyectoId}
              analisisId={analisis.analisis_id}
              hallazgos={analisis.hallazgos}
              onSeleccionar={setSeleccionado}
            />
            <TiraConteo
              conteos={conteos}
              resumen={`${analisis.total} hallazgos · ${analisis.reglas_evaluadas.length} reglas evaluadas · motor ${analisis.version_motor}`}
              onCambio={setFiltro}
            />

            <div
              role="group"
              aria-label="Filtrar por tipo de problema"
              className="flex h-10 items-center gap-1 rounded-lg border border-borde bg-superficie px-1 text-cuerpo tabular-nums"
            >
              {[
                { tipo: null, texto: 'Todos', total: analisis.hallazgos.length },
                ...conteosTipo.map((c) => ({
                  tipo: c.tipo,
                  texto: ETIQUETA_TIPO[c.tipo],
                  total: c.total,
                })),
              ].map((op) => {
                const activa = filtroTipo === op.tipo;
                return (
                  <button
                    key={op.texto}
                    type="button"
                    aria-pressed={activa}
                    onClick={() => setFiltroTipo(op.tipo)}
                    className={cn(
                      // Sin transición, igual que la tira de severidad (sistema.md §10).
                      'inline-flex h-8 items-center gap-2 rounded-md border px-2.5 text-texto',
                      'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco',
                      activa
                        ? 'border-acento-fuerte bg-acento-suave'
                        : 'border-transparent hover:bg-superficie-suave',
                    )}
                  >
                    <span className="font-semibold">{op.total}</span>
                    {op.texto}
                  </button>
                );
              })}
            </div>

            <div className="grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
              <Card className="min-w-0 animar-aparicion">
                <CardHeader>
                  <CardTitle>Hallazgos ({visibles.length})</CardTitle>
                </CardHeader>
                <CardContent className="p-0 sm:p-6">
                  {visibles.length === 0 ? (
                    <p className="p-6 text-cuerpo text-texto-suave">
                      Sin hallazgos con este filtro.
                    </p>
                  ) : (
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Archivo:línea</TableHead>
                          <TableHead>Tipo</TableHead>
                          <TableHead>Severidad</TableHead>
                          <TableHead>Mensaje</TableHead>
                          <TableHead>Regla</TableHead>
                          <TableHead>Instrumento</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {visibles.map((h) => (
                          <TableRow
                            key={h.id}
                            data-state={seleccionado?.id === h.id ? 'selected' : undefined}
                            className="cursor-pointer"
                            onClick={() => setSeleccionado(h)}
                          >
                            <TableCell>
                              <button
                                type="button"
                                className="font-mono text-meta text-marca underline-offset-2 hover:underline"
                                onClick={() => setSeleccionado(h)}
                              >
                                {h.archivo}:{h.linea}
                              </button>
                            </TableCell>
                            <TableCell>
                              <Badge variant={tipoDe(h) === 'seguridad' ? 'marca' : 'neutro'}>
                                {ETIQUETA_TIPO[tipoDe(h)]}
                              </Badge>
                              <div className="mt-1 text-meta text-texto-suave">
                                {nombreRf(h.rf)}
                              </div>
                            </TableCell>
                            <TableCell>
                              <BadgeSeveridad nivel={A_BADGE[h.severidad]} />
                            </TableCell>
                            <TableCell className="min-w-56 whitespace-normal break-words text-meta">
                              {h.mensaje}
                            </TableCell>
                            <TableCell className="font-mono text-meta">{h.regla}</TableCell>
                            <TableCell className="text-meta">
                              {h.instrumento.nombre} {h.instrumento.version}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  )}
                </CardContent>
              </Card>

              <div className="min-w-0 space-y-6">
                {seleccionado ? (
                  <>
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
            </div>

            <details className="rounded-md border border-borde bg-superficie p-4">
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
