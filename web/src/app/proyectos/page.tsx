'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { apiFetch } from '@/lib/api';

interface Proyecto {
  id: string;
  nombre: string;
  descripcion?: string;
  creado_en?: string;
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
      const data = await apiFetch<Proyecto[]>('/proyectos');
      setProyectos(Array.isArray(data) ? data : []);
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
      await apiFetch('/proyectos', {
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
            <h1 className="text-2xl font-bold tracking-tight text-marca">SENTINELS</h1>
            <p className="text-sm text-texto-secundario">Gestión y diagnóstico de proyectos Python</p>
          </div>
          <button
            onClick={() => {
              setErrorModal(null);
              setModalAbierto(true);
            }}
            className="bg-marca hover:bg-marca-hover text-white font-medium px-4 py-2 rounded shadow-sm text-sm transition-colors"
          >
            + Nuevo proyecto
          </button>
        </div>

        {/* Mensaje de error general si la API falla */}
        {errorCarga && (
          <div className="bg-peligro-fondo border border-peligro-borde text-peligro text-xs p-4 rounded-lg flex justify-between items-center">
            <span>⚠ {errorCarga}</span>
            <button onClick={cargarProyectos} className="underline font-semibold ml-4">
              Reintentar
            </button>
          </div>
        )}

        {/* Listado de proyectos */}
        {cargando ? (
          <div className="py-12 text-center text-sm text-texto-secundario">
            Cargando proyectos...
          </div>
        ) : proyectos.length === 0 && !errorCarga ? (
          <div className="bg-superficie border border-borde rounded-lg p-12 text-center">
            <p className="text-texto-secundario text-sm mb-4">No tienes proyectos registrados aún.</p>
            <button
              onClick={() => setModalAbierto(true)}
              className="text-sm text-acento hover:text-acento-hover font-medium underline"
            >
              Crea tu primer proyecto para comenzar
            </button>
          </div>
        ) : (
          <div className="grid gap-4">
            {proyectos.map((proyecto) => (
              <div
                key={proyecto.id}
                className="bg-superficie border border-borde rounded-lg p-5 shadow-sm hover:shadow transition-shadow flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4"
              >
                <div className="space-y-1">
                  <h2 className="text-base font-semibold text-texto">{proyecto.nombre}</h2>
                  <p className="text-sm text-texto-secundario">
                    {proyecto.descripcion || 'Sin descripción'}
                  </p>
                  <p className="text-xs text-texto-secundario pt-1">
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
                    className="bg-acento hover:bg-acento-hover text-white px-4 py-2 rounded text-xs font-semibold shadow-sm transition-colors"
                  >
                    Cargar código / Configurar ➔
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Modal: Crear nuevo proyecto */}
        {modalAbierto && (
          <div className="fixed inset-0 bg-black/40 flex items-center justify-center p-4 z-50">
            <div className="bg-superficie border border-borde rounded-lg max-w-md w-full p-6 shadow-xl space-y-4">
              <div className="flex justify-between items-center border-b border-borde pb-3">
                <h3 className="font-bold text-base text-texto">Crear Nuevo Proyecto</h3>
                <button
                  onClick={() => setModalAbierto(false)}
                  className="text-texto-secundario hover:text-texto text-sm"
                >
                  ✕
                </button>
              </div>

              {errorModal && (
                <div className="bg-peligro-fondo border border-peligro-borde text-peligro text-xs p-3 rounded font-medium">
                  {errorModal}
                </div>
              )}

              <form onSubmit={handleCrearProyecto} className="space-y-4 text-sm">
                <div>
                  <label className="block font-medium mb-1 text-xs uppercase tracking-wide text-texto">
                    Nombre del proyecto *
                  </label>
                  <input
                    type="text"
                    required
                    value={nombre}
                    onChange={(e) => setNombre(e.target.value)}
                    placeholder="ej. analizador-datos-python"
                    className="w-full border border-borde rounded px-3 py-2 bg-fondo text-texto focus:outline-none focus:ring-1 focus:ring-marca"
                  />
                </div>

                <div>
                  <label className="block font-medium mb-1 text-xs uppercase tracking-wide text-texto">
                    Descripción (opcional)
                  </label>
                  <textarea
                    rows={3}
                    value={descripcion}
                    onChange={(e) => setDescripcion(e.target.value)}
                    placeholder="Breve resumen del propósito del proyecto..."
                    className="w-full border border-borde rounded px-3 py-2 bg-fondo text-texto focus:outline-none focus:ring-1 focus:ring-marca resize-none"
                  />
                </div>

                <div className="flex justify-end gap-2 pt-3 border-t border-borde">
                  <button
                    type="button"
                    onClick={() => setModalAbierto(false)}
                    disabled={guardando}
                    className="px-4 py-2 border border-borde rounded text-xs font-medium text-texto-secundario hover:bg-fondo"
                  >
                    Cancelar
                  </button>
                  <button
                    type="submit"
                    disabled={guardando}
                    className="px-4 py-2 bg-marca hover:bg-marca-hover text-white rounded text-xs font-semibold transition-colors"
                  >
                    {guardando ? 'Guardando...' : 'Crear proyecto'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}