'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { apiJson } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Skeleton } from '@/components/ui/skeleton';
import { BotonBorrarProyecto } from '@/components/boton-borrar-proyecto';

interface Proyecto {
  id: string;
  nombre: string;
  descripcion?: string;
  creado_en?: string;
}

interface RespuestaProyectos {
  proyectos?: Proyecto[];
}

export default function ProyectosPage() {
  const [proyectos, setProyectos] = useState<Proyecto[]>([]);
  const [cargando, setCargando] = useState<boolean>(true);
  const [errorCarga, setErrorCarga] = useState<string | null>(null);
  const [modalAbierto, setModalAbierto] = useState<boolean>(false);
  const [guardando, setGuardando] = useState<boolean>(false);
  const [errorModal, setErrorModal] = useState<string | null>(null);

  const [nombre, setNombre] = useState('');
  const [descripcion, setDescripcion] = useState('');

  const cargarProyectos = async () => {
    setCargando(true);
    setErrorCarga(null);
    try {
      const data = (await apiJson('/proyectos')) as RespuestaProyectos | Proyecto[];
      if (Array.isArray(data)) {
        setProyectos(data);
      } else if (data && Array.isArray(data.proyectos)) {
        setProyectos(data.proyectos);
      } else {
        setProyectos([]);
      }
    } catch (err: unknown) {
      setProyectos([]);
      setErrorCarga(err instanceof Error ? err.message : 'No se pudieron cargar los proyectos');
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    cargarProyectos();
  }, []);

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

  return (
    <div className="min-h-screen bg-fondo text-texto font-sans p-6 sm:p-10">
      <div className="max-w-5xl mx-auto space-y-6">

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
            className="bg-acento hover:bg-acento-hover text-marca font-semibold"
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
          <div className="grid gap-4" aria-label="Cargando proyectos">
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
        ) : (
          <div className="grid gap-4 animar-aparicion">
            {proyectos.map((proyecto) => (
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
                      {proyecto.creado_en
                        ? new Date(proyecto.creado_en).toLocaleDateString('es-MX', {
                            year: 'numeric',
                            month: 'short',
                            day: 'numeric',
                          })
                        : 'Reciente'}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <Link
                      href={`/proyectos/${proyecto.id}`}
                      className="no-underline bg-acento hover:bg-acento-hover text-marca px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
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
            ))}
          </div>
        )}

        {/* Modal: Crear nuevo proyecto */}
        {modalAbierto && (
          <div className="fixed inset-0 bg-velo flex items-center justify-center p-4 z-50">
            <Card className="bg-superficie-elevada border-borde max-w-md w-full shadow-lg">
              <CardContent className="p-6 space-y-4">
                <div className="flex justify-between items-center border-b border-borde pb-3">
                  <h3 className="font-bold text-h3 text-texto">Crear Nuevo Proyecto</h3>
                  <button
                    type="button"
                    onClick={() => setModalAbierto(false)}
                    className="text-texto-suave hover:text-texto text-cuerpo"
                  >
                    ✕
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
                      className="bg-acento hover:bg-acento-hover text-marca font-semibold"
                    >
                      {guardando ? 'Guardando...' : 'Crear proyecto'}
                    </Button>
                  </div>
                </form>
              </CardContent>
            </Card>
          </div>
        )}

      </div>
    </div>
  );
}