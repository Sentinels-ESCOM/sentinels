'use client';

import React, { useState, useEffect, useCallback } from 'react';
import Link from 'next/link';
import { apiJson, ErrorApi } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Skeleton } from '@/components/ui/skeleton';
import { BotonBorrarProyecto } from '@/components/boton-borrar-proyecto';
import { PaginaApp } from '@/components/sentinels/pagina-app';
import { esperarServidor, TEXTO_DESPERTANDO } from '@/lib/servidor-dormido';

interface Proyecto {
  id: string;
  nombre: string;
  descripcion?: string;
  creado_en?: string;
}

interface RespuestaProyectos {
  proyectos?: Proyecto[];
}

interface AnalisisUltimo {
  total: number;
  creado_en: string;
}

// Estado del último análisis de cada tarjeta (SP5-A27.3)
type UltimoAnalisis =
  | { estado: 'cargando' }
  | { estado: 'con-analisis'; total: number; creadoEn: string }
  | { estado: 'sin-analisis' }
  | { estado: 'error'; mensaje: string };

// Compara sin mayúsculas ni acentos: «analisis» encuentra «Análisis» (SP5-A27.2)
const normalizar = (texto: string) =>
  texto.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();

const formatearFecha = (iso: string) =>
  new Date(iso).toLocaleDateString('es-MX', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });

async function leerUltimoAnalisis(proyectoId: string): Promise<UltimoAnalisis> {
  try {
    const data = (await apiJson(`/proyectos/${proyectoId}/analisis/ultimo`)) as AnalisisUltimo;
    return { estado: 'con-analisis', total: data.total, creadoEn: data.creado_en };
  } catch (err: unknown) {
    // El proyecto es del usuario (salió de GET /proyectos): un 404 aquí es «sin análisis»
    if (err instanceof ErrorApi && err.status === 404) {
      return { estado: 'sin-analisis' };
    }
    return {
      estado: 'error',
      mensaje: err instanceof Error ? err.message : 'No se pudo leer el último análisis',
    };
  }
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

  // Cada tarjeta pide su último análisis por separado: si uno falla, los demás se muestran
  const cargarUltimos = useCallback((lista: Proyecto[]) => {
    setUltimos(Object.fromEntries(lista.map((p) => [p.id, { estado: 'cargando' } as const])));
    lista.forEach(async (p) => {
      const ultimo = await leerUltimoAnalisis(p.id);
      setUltimos((actuales) => ({ ...actuales, [p.id]: ultimo }));
    });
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

  return (
    <main className="min-h-screen bg-fondo text-texto font-sans">
      <PaginaApp ancho="formulario">

        {/* Encabezado */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-borde pb-5">
          <div>
            <h1 className="text-h1 font-bold tracking-tight text-marca">SENTINELS</h1>
            <p className="text-cuerpo text-texto-suave">Gestión y diagnóstico de proyectos Python</p>
          </div>
          <Button
            variant="primario"
            onClick={() => {
              setErrorModal(null);
              setModalAbierto(true);
            }}
            className="bg-acento hover:bg-acento-hover text-texto-sobre-acento font-semibold"
          >
            + Nuevo proyecto
          </Button>
        </div>

        {/* Mensaje de error honesto con API apagada */}
        {errorCarga && (
          <Alert className="bg-error-suave border-error text-error">
            <AlertDescription className="flex justify-between items-center w-full text-cuerpo">
              <span>⚠ {errorCarga}</span>
              <Button
                variant="secundario"
                onClick={cargarProyectos}
                className="border-error text-error hover:bg-error-suave ml-4"
              >
                Reintentar
              </Button>
            </AlertDescription>
          </Alert>
        )}

        {/* Listado de proyectos */}
        {cargando ? (
          <div className="grid gap-4" role="status" aria-label="Cargando proyectos" aria-live="polite">
            {despertando ? (
              <Alert estado="info">
                <AlertDescription>{TEXTO_DESPERTANDO}</AlertDescription>
              </Alert>
            ) : null}
            {[1, 2, 3].map((i) => (
              <Card
                key={i}
                className="bg-superficie border-borde shadow-sm"
              >
                <CardContent className="p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                  <div className="space-y-2 w-full sm:w-2/3">
                    <Skeleton className="h-6 w-1/3" />
                    <Skeleton className="h-4 w-3/4" />
                    <Skeleton className="h-3 w-1/4 pt-1" />
                  </div>
                  <Skeleton className="h-10 w-44 rounded-md" />
                </CardContent>
              </Card>
            ))}
          </div>
        ) : proyectos.length === 0 && !errorCarga ? (
          <Card className="bg-superficie border-borde text-center py-10">
            <CardContent className="space-y-4">
              <p className="text-texto-suave text-cuerpo">No tienes proyectos registrados aún.</p>
              <Button
                variant="secundario"
                onClick={() => setModalAbierto(true)}
                className="text-marca border-borde-control hover:bg-superficie-suave"
              >
                Crea tu primer proyecto para comenzar
              </Button>
            </CardContent>
          </Card>
        ) : proyectos.length === 0 ? null : (
          <div className="space-y-4 animar-aparicion">
            {/* Búsqueda por nombre (SP5-A27.2, mockup 1) */}
            <div className="space-y-1.5">
              <Label htmlFor="buscar-proyecto" className="text-meta font-medium text-texto">
                Buscar proyecto
              </Label>
              <Input
                id="buscar-proyecto"
                type="search"
                value={busqueda}
                onChange={(e) => setBusqueda(e.target.value)}
                placeholder="Escribe parte del nombre…"
                className="bg-fondo border-borde-control text-texto"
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
                  <Button
                    variant="secundario"
                    onClick={() => setBusqueda('')}
                    className="text-marca border-borde-control hover:bg-superficie-suave"
                  >
                    Limpiar búsqueda
                  </Button>
                </CardContent>
              </Card>
            ) : (
          <div className="grid gap-4">
            {proyectosFiltrados.map((proyecto) => {
              const ultimo = ultimos[proyecto.id] ?? { estado: 'cargando' };
              return (
              <Card
                key={proyecto.id}
                className="bg-superficie border-borde shadow-sm hover:shadow transition-shadow"
              >
                <CardContent className="p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                  <div className="space-y-1">
                    <h2 className="text-h3 font-semibold text-texto">{proyecto.nombre}</h2>
                    <p className="text-cuerpo text-texto-secundario">
                      {proyecto.descripcion || 'Sin descripción'}
                    </p>
                    <p className="text-meta text-texto-suave pt-1">
                      Creado el:{' '}
                      {proyecto.creado_en ? formatearFecha(proyecto.creado_en) : 'Reciente'}
                    </p>
                    {/* Último análisis (SP5-A27.3, mockup 1) */}
                    <p className="text-meta text-texto-secundario" aria-live="polite">
                      {ultimo.estado === 'cargando' && 'Consultando el último análisis…'}
                      {ultimo.estado === 'con-analisis' && (
                        <>
                          Último análisis:{' '}
                          {ultimo.creadoEn ? formatearFecha(ultimo.creadoEn) : 'sin fecha'} ·{' '}
                          <span className="font-semibold text-texto">
                            {ultimo.total} {ultimo.total === 1 ? 'hallazgo' : 'hallazgos'}
                          </span>
                        </>
                      )}
                      {ultimo.estado === 'sin-analisis' && 'Sin análisis'}
                      {ultimo.estado === 'error' && (
                        <span className="text-error">
                          No se pudo leer el último análisis: {ultimo.mensaje}
                        </span>
                      )}
                    </p>
                  </div>
                  <div className="flex flex-wrap items-center gap-3">
                    {ultimo.estado === 'con-analisis' && (
                      <Link
                        href={`/proyectos/${proyecto.id}/analisis`}
                        aria-label={`Ver reporte de «${proyecto.nombre}»`}
                        className="no-underline bg-acento hover:bg-acento-hover text-texto-sobre-acento px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
                      >
                        Ver reporte
                      </Link>
                    )}
                    {ultimo.estado === 'sin-analisis' && (
                      <Link
                        href={`/proyectos/${proyecto.id}/analisis`}
                        aria-label={`Analizar «${proyecto.nombre}»`}
                        className="no-underline bg-acento hover:bg-acento-hover text-texto-sobre-acento px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
                      >
                        Analizar
                      </Link>
                    )}
                    <Link
                      href={`/proyectos/${proyecto.id}`}
                      aria-label={`Cargar código / Configurar «${proyecto.nombre}»`}
                      className="no-underline border border-borde-control text-marca hover:bg-superficie-suave px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
                    >
                      Cargar código / Configurar ➔
                    </Link>
                    <BotonBorrarProyecto
                      projectId={proyecto.id}
                      projectName={proyecto.nombre}
                      onDeleted={(deletedProjectId) =>
                        setProyectos((actuales) =>
                          actuales.filter(
                            (actual) => actual.id !== deletedProjectId,
                          ),
                        )
                      }
                    />
                  </div>
                </CardContent>
              </Card>
              );
            })}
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
                  <Alert className="bg-error-suave border-error text-error">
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
                      className="bg-fondo border-borde-control text-texto"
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
                      className="bg-fondo border-borde-control text-texto resize-none"
                    />
                  </div>

                  <div className="flex justify-end gap-2 pt-3 border-t border-borde">
                    <Button
                      type="button"
                      variant="secundario"
                      onClick={() => setModalAbierto(false)}
                      disabled={guardando}
                      className="border-borde-control text-texto-secundario hover:bg-superficie-suave"
                    >
                      Cancelar
                    </Button>
                    <Button
                      type="submit"
                      variant="primario"
                      disabled={guardando}
                      className="bg-acento hover:bg-acento-hover text-texto-sobre-acento font-semibold"
                    >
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