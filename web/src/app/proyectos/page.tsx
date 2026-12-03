'use client';

import React, { useState, useEffect, useCallback, useRef } from 'react';
import Link from 'next/link';
import { Plus } from 'lucide-react';
import { apiJson } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { BotonBorrarProyecto } from '@/components/boton-borrar-proyecto';
import { PaginaApp } from '@/components/sentinels/pagina-app';
import { EstadoServidorDespertando } from '@/components/sentinels/indicadores-estado';
import { esperarServidor } from '@/lib/servidor-dormido';
import { fechaRelativa } from '@/lib/inicio';
import { resolverUltimosDeLista, type UltimoAnalisis } from '@/lib/ultimo-analisis';

interface Proyecto {
  id: string;
  nombre: string;
  descripcion?: string;
  creado_en?: string;
  /** S043-P5: con valor, null (nunca analizado) o ausente (API vieja: se pide aparte). */
  ultimo_analisis?: { total: number; creado_en: string } | null;
}

interface RespuestaProyectos {
  proyectos?: Proyecto[];
}

// Compara sin mayúsculas ni acentos: «analisis» encuentra «Análisis» (SP5-A27.2)
const normalizar = (texto: string) =>
  texto.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();

const formatearFecha = (iso: string) =>
  new Date(iso).toLocaleDateString('es-MX', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });

// S043-P2: «Último análisis» de cada renglón. Ningún estado se queda para siempre (lib/ultimo-analisis).
function CeldaUltimoAnalisis({ ultimo }: { ultimo: UltimoAnalisis }) {
  if (ultimo.estado === 'cargando') {
    return <Skeleton className="h-4 w-36" aria-label="Consultando el último análisis" />;
  }
  if (ultimo.estado === 'con-analisis') {
    return (
      <span>
        {fechaRelativa(ultimo.creadoEn)} ·{' '}
        <span className="font-semibold text-texto">
          {ultimo.total} {ultimo.total === 1 ? 'hallazgo' : 'hallazgos'}
        </span>
      </span>
    );
  }
  if (ultimo.estado === 'sin-analisis') {
    return <span className="text-texto-terciario">Aún sin analizar</span>;
  }
  return <span className="text-error">No se pudo consultar</span>;
}

export default function ProyectosPage() {
  const [proyectos, setProyectos] = useState<Proyecto[]>([]);
  const [busqueda, setBusqueda] = useState('');
  const [ultimos, setUltimos] = useState<Record<string, UltimoAnalisis>>({});
  const [cargando, setCargando] = useState<boolean>(true);
  // SP7-A21: pasaron 5 s sin respuesta; el servidor de Render probablemente está dormido
  const [despertando, setDespertando] = useState<boolean>(false);
  const [errorCarga, setErrorCarga] = useState<string | null>(null);
  const [modalAbierto, setModalAbierto] = useState<boolean>(false);
  const [guardando, setGuardando] = useState<boolean>(false);
  const [errorModal, setErrorModal] = useState<string | null>(null);

  const [nombre, setNombre] = useState('');
  const [descripcion, setDescripcion] = useState('');

  // Cada recarga de la lista invalida las respuestas tardías de la anterior.
  const generacion = useRef(0);

  // S043-P5: la lista ya trae el último análisis de cada proyecto (0 peticiones más). Si la API es la
  // vieja y no lo trae, S043-P2: una petición (/inicio) resuelve a los que trae; los demás de a pocos.
  const cargarUltimos = useCallback((lista: Proyecto[]) => {
    const mia = ++generacion.current;
    setUltimos(Object.fromEntries(lista.map((p) => [p.id, { estado: 'cargando' } as const])));
    void resolverUltimosDeLista(
      lista,
      (ruta, signal) => apiJson(ruta, { signal }),
      (id, ultimo) => {
        if (generacion.current === mia) setUltimos((actuales) => ({ ...actuales, [id]: ultimo }));
      },
    );
  }, []);

  const cargarProyectos = useCallback(async () => {
    setCargando(true);
    setDespertando(false);
    setErrorCarga(null);
    try {
      // A los 5 s avisa que el servidor despierta; a los 90 s se rinde con «Reintentar»
      const data = (await esperarServidor((signal) => apiJson('/proyectos', { signal }), {
        alTardar: () => setDespertando(true),
      })) as RespuestaProyectos | Proyecto[];
      let lista: Proyecto[] = [];
      if (Array.isArray(data)) {
        lista = data;
      } else if (data && Array.isArray(data.proyectos)) {
        lista = data.proyectos;
      }
      setProyectos(lista);
      cargarUltimos(lista);
    } catch (err: unknown) {
      setProyectos([]);
      setUltimos({});
      setErrorCarga(err instanceof Error ? err.message : 'No se pudieron cargar los proyectos');
    } finally {
      setCargando(false);
      setDespertando(false);
    }
  }, [cargarUltimos]);

  useEffect(() => {
    cargarProyectos();
  }, [cargarProyectos]);

  const handleCrearProyecto = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!nombre.trim()) {
      setErrorModal('El nombre del proyecto es obligatorio');
      return;
    }

    setGuardando(true);
    setErrorModal(null);

    try {
      await apiJson('/proyectos', {
        method: 'POST',
        body: JSON.stringify({ nombre: nombre.trim(), descripcion: descripcion.trim() }),
      });
      setNombre('');
      setDescripcion('');
      setModalAbierto(false);
      await cargarProyectos();
    } catch (err: unknown) {
      setErrorModal(err instanceof Error ? err.message : 'Error al crear el proyecto');
    } finally {
      setGuardando(false);
    }
  };

  const textoBusqueda = normalizar(busqueda);
  const proyectosFiltrados = textoBusqueda
    ? proyectos.filter((p) => normalizar(p.nombre).includes(textoBusqueda))
    : proyectos;

  const abrirModal = () => {
    setErrorModal(null);
    setModalAbierto(true);
  };

  return (
    <main className="min-h-screen bg-fondo text-texto font-sans">
      <PaginaApp ancho="tablero">
        {/* Encabezado: el mismo sistema que Inicio (título, contador y una acción primaria) */}
        <div className="flex flex-wrap items-center gap-x-3 gap-y-3 border-b border-borde pb-4">
          <h1 className="text-h1 font-semibold text-marca">Proyectos</h1>
          {!cargando && !errorCarga ? (
            <span className="text-cuerpo text-texto-terciario tabular-nums" aria-live="polite">
              {proyectos.length} {proyectos.length === 1 ? 'proyecto' : 'proyectos'}
            </span>
          ) : null}
          <Button variant="primario" onClick={abrirModal} className="ml-auto">
            <Plus aria-hidden />
            Nuevo proyecto
          </Button>
        </div>

        {/* Mensaje de error honesto con API apagada */}
        {errorCarga && (
          <Alert estado="error">
            <AlertDescription className="flex w-full items-center justify-between text-cuerpo">
              <span>{errorCarga}</span>
              <Button variant="secundario" onClick={cargarProyectos} className="ml-4">
                Reintentar
              </Button>
            </AlertDescription>
          </Alert>
        )}

        {/* Listado de proyectos */}
        {cargando ? (
          <div className="grid gap-3" role="status" aria-label="Cargando proyectos" aria-live="polite">
            {despertando ? <EstadoServidorDespertando /> : null}
            <div className="rounded-xl border border-borde bg-superficie">
              {[1, 2, 3].map((i) => (
                <div key={i} className="flex items-center gap-4 border-b border-borde px-4 py-3 last:border-b-0">
                  <Skeleton className="h-5 w-1/4" />
                  <Skeleton className="h-4 w-1/6" />
                  <Skeleton className="ml-auto h-8 w-40 rounded-md" />
                </div>
              ))}
            </div>
          </div>
        ) : proyectos.length === 0 && !errorCarga ? (
          <Card className="bg-superficie border-borde text-center py-10">
            <CardContent className="space-y-4">
              <p className="text-texto-suave text-cuerpo">No tienes proyectos registrados aún.</p>
              <Button variant="secundario" onClick={abrirModal}>
                Crea tu primer proyecto para comenzar
              </Button>
            </CardContent>
          </Card>
        ) : proyectos.length === 0 ? null : (
          <div className="space-y-4 animar-aparicion">
            {/* Búsqueda por nombre (SP5-A27.2), arriba de la lista */}
            <div className="max-w-md space-y-1.5">
              <Label htmlFor="buscar-proyecto" className="text-meta font-medium text-texto">
                Buscar proyecto
              </Label>
              <Input
                id="buscar-proyecto"
                type="search"
                value={busqueda}
                onChange={(e) => setBusqueda(e.target.value)}
                placeholder="Escribe parte del nombre…"
              />
              {textoBusqueda && (
                <p className="text-meta text-texto-suave" aria-live="polite">
                  {proyectosFiltrados.length} de {proyectos.length} proyectos
                </p>
              )}
            </div>

            {proyectosFiltrados.length === 0 ? (
              <Card className="bg-superficie border-borde text-center py-8">
                <CardContent className="space-y-3">
                  <p className="text-texto-suave text-cuerpo">
                    Ningún proyecto coincide con «{busqueda.trim()}».
                  </p>
                  <Button variant="secundario" onClick={() => setBusqueda('')}>
                    Limpiar búsqueda
                  </Button>
                </CardContent>
              </Card>
            ) : (
              <div className="overflow-hidden rounded-xl border border-borde bg-superficie">
                <Table>
                  <TableHeader>
                    <TableRow className="bg-superficie-suave hover:bg-superficie-suave">
                      <TableHead>Proyecto</TableHead>
                      <TableHead>Creado</TableHead>
                      <TableHead>Último análisis</TableHead>
                      <TableHead>
                        <span className="sr-only">Acciones</span>
                      </TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {proyectosFiltrados.map((proyecto) => {
                      const ultimo = ultimos[proyecto.id] ?? { estado: 'cargando' };
                      const id = encodeURIComponent(proyecto.id);
                      return (
                        <TableRow key={proyecto.id} className="h-12">
                          <TableCell className="max-w-[28rem] whitespace-normal py-2">
                            <Link
                              href={`/proyectos/${id}`}
                              className="font-medium text-texto no-underline hover:text-marca hover:underline"
                            >
                              {proyecto.nombre}
                            </Link>
                            {proyecto.descripcion ? (
                              <p className="truncate text-meta text-texto-terciario">
                                {proyecto.descripcion}
                              </p>
                            ) : null}
                          </TableCell>
                          <TableCell className="text-texto-secundario">
                            {proyecto.creado_en ? formatearFecha(proyecto.creado_en) : 'Reciente'}
                          </TableCell>
                          <TableCell className="text-texto-secundario" aria-live="polite">
                            <CeldaUltimoAnalisis ultimo={ultimo} />
                          </TableCell>
                          <TableCell className="text-right">
                            <span className="inline-flex items-center gap-1">
                              {ultimo.estado === 'con-analisis' ? (
                                <Button asChild variant="secundario" size="sm">
                                  <Link
                                    href={`/proyectos/${id}/analisis`}
                                    aria-label={`Ver hallazgos de «${proyecto.nombre}»`}
                                  >
                                    Ver hallazgos
                                  </Link>
                                </Button>
                              ) : (
                                <Button asChild variant="secundario" size="sm">
                                  <Link
                                    href={`/proyectos/${id}/analisis`}
                                    aria-label={`Analizar código de «${proyecto.nombre}»`}
                                  >
                                    Analizar código
                                  </Link>
                                </Button>
                              )}
                              <Button asChild variant="fantasma" size="sm">
                                <Link
                                  href={`/proyectos/${id}`}
                                  aria-label={`Cargar código o configurar «${proyecto.nombre}»`}
                                >
                                  Configurar
                                </Link>
                              </Button>
                              <BotonBorrarProyecto
                                projectId={proyecto.id}
                                projectName={proyecto.nombre}
                                onDeleted={(deletedProjectId) =>
                                  setProyectos((actuales) =>
                                    actuales.filter((actual) => actual.id !== deletedProjectId),
                                  )
                                }
                              />
                            </span>
                          </TableCell>
                        </TableRow>
                      );
                    })}
                  </TableBody>
                </Table>
              </div>
            )}
          </div>
        )}

        {/* Modal: Crear nuevo proyecto */}
        {modalAbierto && (
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="titulo-nuevo-proyecto"
            className="fixed inset-0 bg-velo flex items-center justify-center p-4 z-50"
          >
            <Card className="bg-superficie-elevada border-borde max-w-md w-full shadow-lg">
              <CardContent className="p-6 space-y-4">
                <div className="flex justify-between items-center border-b border-borde pb-3">
                  <h2 id="titulo-nuevo-proyecto" className="font-bold text-h3 text-texto">Crear Nuevo Proyecto</h2>
                  <button
                    type="button"
                    onClick={() => setModalAbierto(false)}
                    aria-label="Cerrar"
                    className="text-texto-suave hover:text-texto text-cuerpo"
                  >
                    <span aria-hidden="true">✕</span>
                  </button>
                </div>

                {errorModal && (
                  <Alert estado="error">
                    <AlertDescription className="text-meta font-medium">
                      {errorModal}
                    </AlertDescription>
                  </Alert>
                )}

                <form onSubmit={handleCrearProyecto} className="space-y-4 text-cuerpo">
                  <div className="space-y-1.5">
                    <Label htmlFor="nombre-proyecto" className="text-meta uppercase tracking-wide text-texto">
                      Nombre del proyecto *
                    </Label>
                    <Input
                      id="nombre-proyecto"
                      type="text"
                      required
                      value={nombre}
                      onChange={(e) => setNombre(e.target.value)}
                      placeholder="ej. analizador-datos-python"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <Label htmlFor="descripcion-proyecto" className="text-meta uppercase tracking-wide text-texto">
                      Descripción (opcional)
                    </Label>
                    <Textarea
                      id="descripcion-proyecto"
                      rows={3}
                      value={descripcion}
                      onChange={(e) => setDescripcion(e.target.value)}
                      placeholder="Breve resumen del propósito del proyecto..."
                      className="resize-none"
                    />
                  </div>

                  <div className="flex justify-end gap-2 pt-3 border-t border-borde">
                    <Button
                      type="button"
                      variant="secundario"
                      onClick={() => setModalAbierto(false)}
                      disabled={guardando}
                    >
                      Cancelar
                    </Button>
                    <Button type="submit" variant="primario" disabled={guardando}>
                      {guardando ? 'Guardando...' : 'Crear proyecto'}
                    </Button>
                  </div>
                </form>
              </CardContent>
            </Card>
          </div>
        )}
      </PaginaApp>
    </main>
  );
}
