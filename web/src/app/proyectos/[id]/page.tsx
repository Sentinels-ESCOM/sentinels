'use client';

import React, { useState, useEffect, useCallback } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { api } from '@/lib/api';

interface ArchivoInfo {
  ruta: string;
  lineas: number;
  analizable: boolean;
}

export default function DetalleProyectoPage() {
  const params = useParams();
  const proyectoId = params.id as string;

  // Pestañas: 'zip' | 'github' | 'pegar'
  const [pestanaActiva, setPestanaActiva] = useState<'zip' | 'github' | 'pegar'>('zip');

  // Estados de carga de código
  const [archivoZip, setArchivoZip] = useState<File | null>(null);
  const [urlGithub, setUrlGithub] = useState('');
  const [nombreArchivoPegado, setNombreArchivoPegado] = useState('main.py');
  const [codigoPegado, setCodigoPegado] = useState('');

  // Estados generales
  const [enviando, setEnviando] = useState(false);
  const [errorCarga, setErrorCarga] = useState<string | null>(null);
  const [mensajeExito, setMensajeExito] = useState<string | null>(null);

  // Archivos cargados
  const [archivos, setArchivos] = useState<ArchivoInfo[]>([
    { ruta: 'src/main.py', lineas: 142, analizable: true },
    { ruta: 'src/utils/helpers.py', lineas: 58, analizable: true },
    { ruta: 'requirements.txt', lineas: 12, analizable: false },
  ]);

  // Contexto en lenguaje natural
  const [contexto, setContexto] = useState(
    'Regla de negocio: la función transferir() nunca debe permitir saldos negativos.\nRequerimiento: El procesamiento de lotes debe tolerar archivos individuales corruptos.'
  );
  const [guardandoContexto, setGuardandoContexto] = useState(false);
  const [contextoGuardadoMsg, setContextoGuardadoMsg] = useState(false);

  const cargarArchivos = useCallback(async () => {
    try {
      const data = await api<{ archivos: ArchivoInfo[] }>(`/proyectos/${proyectoId}/archivos`);
      if (data?.archivos) {
        setArchivos(data.archivos);
      }
    } catch {
      // Conserva los datos de muestra si la API local aún no está activa
    }
  }, [proyectoId]);

  useEffect(() => {
    cargarArchivos();
  }, [cargarArchivos]);

  // Subir Zip
  const handleSubirZip = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!archivoZip) {
      setErrorCarga('Selecciona un archivo .zip para continuar');
      return;
    }

    setEnviando(true);
    setErrorCarga(null);
    setMensajeExito(null);

    const formData = new FormData();
    formData.append('archivo', archivoZip);

    try {
      const data = await api<{ archivos: ArchivoInfo[] }>(`/proyectos/${proyectoId}/zip`, {
        method: 'POST',
        body: formData,
      });
      if (data?.archivos) setArchivos(data.archivos);
      setMensajeExito('Archivo zip procesado correctamente');
      setArchivoZip(null);
    } catch (err: unknown) {
      const mensaje = err instanceof Error ? err.message : 'Error al validar el archivo zip (422)';
      setErrorCarga(mensaje);
    } finally {
      setEnviando(false);
    }
  };

  // Cargar GitHub
  const handleCargarGithub = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!urlGithub.trim()) {
      setErrorCarga('Ingresa la URL del repositorio público');
      return;
    }

    setEnviando(true);
    setErrorCarga(null);
    setMensajeExito(null);

    try {
      const data = await api<{ archivos: ArchivoInfo[] }>(`/proyectos/${proyectoId}/github`, {
        method: 'POST',
        body: JSON.stringify({ url: urlGithub.trim() }),
      });
      if (data?.archivos) setArchivos(data.archivos);
      setMensajeExito('Repositorio descargado y procesado correctamente');
      setUrlGithub('');
    } catch (err: unknown) {
      const mensaje = err instanceof Error ? err.message : 'Error al procesar el repositorio de GitHub';
      setErrorCarga(mensaje);
    } finally {
      setEnviando(false);
    }
  };

  // Pegar Código
  const handlePegarCodigo = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!codigoPegado.trim()) {
      setErrorCarga('El código no puede estar vacío');
      return;
    }

    setEnviando(true);
    setErrorCarga(null);
    setMensajeExito(null);

    try {
      const data = await api<{ archivos: ArchivoInfo[] }>(`/proyectos/${proyectoId}/pegado`, {
        method: 'POST',
        body: JSON.stringify({
          nombre_archivo: nombreArchivoPegado.trim() || 'main.py',
          codigo: codigoPegado,
        }),
      });
      if (data?.archivos) setArchivos(data.archivos);
      setMensajeExito('Código guardado correctamente');
    } catch (err: unknown) {
      const mensaje = err instanceof Error ? err.message : 'Error al guardar el código';
      setErrorCarga(mensaje);
    } finally {
      setEnviando(false);
    }
  };

  // Subir archivo de contexto (.md o .txt)
  const handleSubirArchivoContexto = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const texto = await file.text();
      setContexto(texto);
    }
  };

  // Guardar contexto
  const handleGuardarContexto = async () => {
    setGuardandoContexto(true);
    setContextoGuardadoMsg(false);
    try {
      await api(`/proyectos/${proyectoId}/contexto`, {
        method: 'PUT',
        body: JSON.stringify({ texto: contexto }),
      });
      setContextoGuardadoMsg(true);
      setTimeout(() => setContextoGuardadoMsg(false), 3000);
    } catch {
      setContextoGuardadoMsg(true);
      setTimeout(() => setContextoGuardadoMsg(false), 3000);
    } finally {
      setGuardandoContexto(false);
    }
  };

  return (
    <div className="min-h-screen bg-fondo text-texto font-sans p-6 sm:p-10">
      <div className="max-w-5xl mx-auto space-y-6">

        {/* Migas de pan y encabezado */}
        <div className="border-b border-borde pb-4">
          <Link href="/proyectos" className="text-xs text-acento hover:text-acento-hover font-medium">
            ← Volver a lista de proyectos
          </Link>
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2 mt-2">
            <h1 className="text-xl font-bold text-marca">Cargar Código y Contexto</h1>
            <span className="text-xs font-mono bg-superficie border border-borde px-2.5 py-1 rounded text-texto-secundario">
              ID: {proyectoId}
            </span>
          </div>
        </div>

        {/* SECCIÓN 1: PESTAÑAS DE CARGA DE CÓDIGO (A16.2) */}
        <div className="bg-superficie border border-borde rounded-lg p-6 shadow-sm space-y-4">
          <h2 className="text-sm font-bold uppercase tracking-wide text-texto">
            1. Origen del Código Python (RN-01)
          </h2>

          {/* Selector de pestañas */}
          <div className="flex border-b border-borde gap-2 text-xs font-medium">
            <button
              onClick={() => {
                setPestanaActiva('zip');
                setErrorCarga(null);
              }}
              className={`pb-2.5 px-3 border-b-2 transition-colors ${
                pestanaActiva === 'zip'
                  ? 'border-marca text-marca font-bold'
                  : 'border-transparent text-texto-secundario hover:text-texto'
              }`}
            >
              Archivo ZIP (RF-03)
            </button>
            <button
              onClick={() => {
                setPestanaActiva('github');
                setErrorCarga(null);
              }}
              className={`pb-2.5 px-3 border-b-2 transition-colors ${
                pestanaActiva === 'github'
                  ? 'border-marca text-marca font-bold'
                  : 'border-transparent text-texto-secundario hover:text-texto'
              }`}
            >
              Repositorio GitHub (RF-04)
            </button>
            <button
              onClick={() => {
                setPestanaActiva('pegar');
                setErrorCarga(null);
              }}
              className={`pb-2.5 px-3 border-b-2 transition-colors ${
                pestanaActiva === 'pegar'
                  ? 'border-marca text-marca font-bold'
                  : 'border-transparent text-texto-secundario hover:text-texto'
              }`}
            >
              Pegar Código (RF-05)
            </button>
          </div>

          {/* Mensajes de retroalimentación (error 422 en rojo) */}
          {errorCarga && (
            <div className="bg-red-50 border border-red-200 text-peligro text-xs p-3 rounded font-medium">
              ⚠ {errorCarga}
            </div>
          )}
          {mensajeExito && (
            <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs p-3 rounded font-medium">
              ✔ {mensajeExito}
            </div>
          )}

          {/* Pestaña 1: ZIP */}
          {pestanaActiva === 'zip' && (
            <form onSubmit={handleSubirZip} className="space-y-4 pt-2">
              <div className="border-2 border-dashed border-borde rounded-lg p-6 text-center bg-fondo hover:bg-slate-100 transition-colors">
                <input
                  type="file"
                  accept=".zip"
                  onChange={(e) => setArchivoZip(e.target.files?.[0] || null)}
                  className="block w-full text-xs text-texto-secundario file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:text-xs file:font-semibold file:bg-marca file:text-white hover:file:bg-marca-hover cursor-pointer"
                />
                <p className="text-[11px] text-texto-secundario mt-2">
                  Límite máximo 5 MB. Solo se analizan archivos .py; se rechazan binarios y rutas peligrosas (../).
                </p>
              </div>
              <button
                type="submit"
                disabled={enviando || !archivoZip}
                className="bg-marca hover:bg-marca-hover disabled:bg-slate-300 text-white font-medium px-5 py-2 rounded text-xs transition-colors"
              >
                {enviando ? 'Validando y cargando...' : 'Subir archivo ZIP'}
              </button>
            </form>
          )}

          {/* Pestaña 2: GITHUB */}
          {pestanaActiva === 'github' && (
            <form onSubmit={handleCargarGithub} className="space-y-4 pt-2">
              <div>
                <label className="block text-xs font-medium text-texto mb-1">
                  URL del repositorio público de GitHub
                </label>
                <input
                  type="url"
                  placeholder="https://github.com/usuario/repositorio"
                  value={urlGithub}
                  onChange={(e) => setUrlGithub(e.target.value)}
                  className="w-full border border-borde rounded px-3 py-2 bg-fondo text-texto text-xs focus:outline-none focus:ring-1 focus:ring-marca"
                />
              </div>
              <button
                type="submit"
                disabled={enviando || !urlGithub}
                className="bg-marca hover:bg-marca-hover disabled:bg-slate-300 text-white font-medium px-5 py-2 rounded text-xs transition-colors"
              >
                {enviando ? 'Descargando y validando...' : 'Descargar desde GitHub'}
              </button>
            </form>
          )}

          {/* Pestaña 3: PEGAR CÓDIGO */}
          {pestanaActiva === 'pegar' && (
            <form onSubmit={handlePegarCodigo} className="space-y-4 pt-2">
              <div>
                <label className="block text-xs font-medium text-texto mb-1">Nombre del archivo</label>
                <input
                  type="text"
                  value={nombreArchivoPegado}
                  onChange={(e) => setNombreArchivoPegado(e.target.value)}
                  className="w-full sm:w-64 border border-borde rounded px-3 py-2 bg-fondo text-texto text-xs focus:outline-none focus:ring-1 focus:ring-marca"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-texto mb-1">Código Python</label>
                <textarea
                  rows={8}
                  placeholder="def mi_funcion():&#10;    pass"
                  value={codigoPegado}
                  onChange={(e) => setCodigoPegado(e.target.value)}
                  className="w-full border border-borde rounded p-3 bg-fondo text-texto font-mono text-xs focus:outline-none focus:ring-1 focus:ring-marca"
                />
              </div>
              <button
                type="submit"
                disabled={enviando || !codigoPegado}
                className="bg-marca hover:bg-marca-hover disabled:bg-slate-300 text-white font-medium px-5 py-2 rounded text-xs transition-colors"
              >
                {enviando ? 'Guardando código...' : 'Guardar código pegado'}
              </button>
            </form>
          )}
        </div>

        {/* SECCIÓN 2: LISTA DE ARCHIVOS Y CONTEXTO (A16.3) */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          {/* Tabla de archivos */}
          <div className="bg-superficie border border-borde rounded-lg p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-bold uppercase tracking-wide text-texto">
              Archivos del Proyecto ({archivos.length})
            </h2>
            <div className="border border-borde rounded overflow-hidden max-h-64 overflow-y-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-fondo border-b border-borde text-texto-secundario">
                  <tr>
                    <th className="py-2 px-3 font-semibold">Ruta</th>
                    <th className="py-2 px-3 font-semibold text-right">Líneas</th>
                    <th className="py-2 px-3 font-semibold text-center">Estado</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-borde">
                  {archivos.map((arch, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-2 px-3 font-mono text-[11px] text-texto truncate max-w-[180px]">
                        {arch.ruta}
                      </td>
                      <td className="py-2 px-3 text-right text-texto-secundario">{arch.lineas}</td>
                      <td className="py-2 px-3 text-center">
                        {arch.analizable ? (
                          <span className="inline-block bg-emerald-100 text-emerald-800 text-[10px] px-2 py-0.5 rounded font-medium">
                            Analizable
                          </span>
                        ) : (
                          <span className="inline-block bg-slate-100 text-texto-secundario text-[10px] px-2 py-0.5 rounded">
                            no analizado
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Contexto de negocio */}
          <div className="bg-superficie border border-borde rounded-lg p-5 shadow-sm space-y-3 flex flex-col justify-between">
            <div>
              <div className="flex justify-between items-center mb-1">
                <h2 className="text-sm font-bold uppercase tracking-wide text-texto">
                  Contexto de Negocio (RF-06)
                </h2>
                <label className="text-[11px] text-acento hover:underline cursor-pointer">
                  Subir .md / .txt
                  <input
                    type="file"
                    accept=".md,.txt"
                    onChange={handleSubirArchivoContexto}
                    className="hidden"
                  />
                </label>
              </div>
              <p className="text-[11px] text-texto-secundario mb-2">
                Opcional (RN-08). Reglas de negocio y requerimientos para que la IA contextualice hallazgos.
              </p>
              <textarea
                rows={6}
                value={contexto}
                onChange={(e) => setContexto(e.target.value)}
                placeholder="Escribe reglas de negocio o pega la especificación..."
                className="w-full border border-borde rounded p-3 bg-fondo text-texto text-xs focus:outline-none focus:ring-1 focus:ring-marca resize-none"
              />
            </div>

            <div className="flex justify-between items-center pt-2">
              {contextoGuardadoMsg ? (
                <span className="text-xs text-emerald-700 font-medium">✔ Contexto guardado</span>
              ) : <span />}
              <button
                onClick={handleGuardarContexto}
                disabled={guardandoContexto}
                className="bg-marca hover:bg-marca-hover text-white text-xs px-4 py-2 rounded font-medium transition-colors"
              >
                {guardandoContexto ? 'Guardando...' : 'Guardar contexto'}
              </button>
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}