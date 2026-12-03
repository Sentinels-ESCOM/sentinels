'use client';

import React, { useState, useEffect, useCallback, useRef } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { LoaderCircle } from 'lucide-react';
import { apiJson } from '@/lib/api';
import { esperarServidor } from '@/lib/servidor-dormido';
import { resolverEstadoError, type EstadoErrorResuelto } from '@/lib/estado-api';
import { enviarConEtapas, type EtapaSubida } from '@/lib/subida';
import {
  EstadoError,
  EstadoProcesando,
  EstadoServidorDespertando,
} from '@/components/sentinels/indicadores-estado';
import { accesoDesdeError, type AccesoProyecto } from '@/lib/acceso-proyecto';
import { ProyectoNoDisponible } from '@/components/sentinels/proyecto-no-disponible';
import { PanelGithub } from '@/components/sentinels/panel-github';
import { leerLlegadaDeGithub, MENSAJE_GITHUB_CONECTADO } from '@/lib/github';
import { AYUDA_ZIP } from '@/lib/carga';
import { PaginaApp } from '@/components/sentinels/pagina-app';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { ANCLA_EDITOR_CONTEXTO } from '@/lib/ruta-contexto';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';

interface ArchivoInfo {
  ruta: string;
  lineas: number;
  analizable: boolean;
}

interface RespuestaArchivos {
  archivos?: ArchivoInfo[];
}

interface RespuestaContexto {
  texto?: string;
  contexto?: string;
}

// SP8-A18: la subida en curso con su etapa, o cortada con su error y cómo repetirla igual
type Subida =
  | { tipo: 'inactiva' }
  | { tipo: 'en-curso'; etapa: EtapaSubida }
  | { tipo: 'error'; etapa: EtapaSubida; error: EstadoErrorResuelto; reintentar: () => void };

export default function DetalleProyectoPage() {
  const params = useParams();
  const proyectoId = params.id as string;

  const [pestanaActiva, setPestanaActiva] = useState<'zip' | 'github' | 'pegar'>('zip');

  const [archivoZip, setArchivoZip] = useState<File | null>(null);
  // El campo nativo se vacía junto con el estado, para poder volver a elegir el mismo archivo
  const entradaZip = useRef<HTMLInputElement>(null);
  const [urlGithub, setUrlGithub] = useState('');
  const [nombreArchivoPegado, setNombreArchivoPegado] = useState('main.py');
  const [codigoPegado, setCodigoPegado] = useState('');

  const [subida, setSubida] = useState<Subida>({ tipo: 'inactiva' });
  const enviando = subida.tipo === 'en-curso';
  const [errorCarga, setErrorCarga] = useState<string | null>(null);
  const [mensajeExito, setMensajeExito] = useState<string | null>(null);
  // S042-P3 (CU-03): al volver de GitHub se abre su pestaña y se avisa que quedó conectado
  const [githubConectado, setGithubConectado] = useState(false);

  useEffect(() => {
    const llegada = leerLlegadaDeGithub(window.location.search);
    if (!llegada.abrirGithub) return;
    setPestanaActiva('github');
    setGithubConectado(llegada.conectado);
    // La señal se usa una vez: al recargar, la página abre como siempre.
    window.history.replaceState(null, '', window.location.pathname);
  }, []);

  const [archivos, setArchivos] = useState<ArchivoInfo[]>([]);
  const [errorArchivos, setErrorArchivos] = useState<string | null>(null);
  // Los controles solo aparecen cuando la API confirma que el proyecto es de la cuenta (SP5-A17.2)
  const [acceso, setAcceso] = useState<AccesoProyecto>({ tipo: 'verificando' });

  const [contexto, setContexto] = useState('');
  const [guardandoContexto, setGuardandoContexto] = useState(false);
  const [errorContexto, setErrorContexto] = useState<string | null>(null);
  const [contextoGuardadoMsg, setContextoGuardadoMsg] = useState(false);
  const [cargandoInicial, setCargandoInicial] = useState(true);
  // SP8-A20: la primera petición pasó de 5 s; el servidor de Render probablemente está dormido
  const [despertando, setDespertando] = useState(false);

  // Consulta de archivos cargados (A12.3). Es también la comprobación de acceso: la ruta
  // responde 404 si el proyecto no existe o es de otra cuenta (proyecto_propio, RN-05).
  const cargarArchivos = useCallback(async () => {
    setErrorArchivos(null);
    setDespertando(false);
    try {
      // A los 5 s avisa que el servidor despierta; a los 90 s se rinde y queda «Reintentar»
      const data = (await esperarServidor(
        (signal) => apiJson(`/proyectos/${proyectoId}/archivos`, { signal }),
        { alTardar: () => setDespertando(true) },
      )) as RespuestaArchivos;
      if (data?.archivos) {
        setArchivos(data.archivos);
      }
      setAcceso({ tipo: 'propio' });
    } catch (err: unknown) {
      setArchivos([]);
      setErrorArchivos(err instanceof Error ? err.message : 'No se pudieron consultar los archivos');
      setAcceso(accesoDesdeError(err));
    } finally {
      setDespertando(false);
    }
  }, [proyectoId]);

  const reintentarAcceso = () => {
    setAcceso({ tipo: 'verificando' });
    cargarArchivos();
    cargarContexto();
  };

  // Consulta de contexto persistido con GET (SP4-A12.3)
  const cargarContexto = useCallback(async () => {
    try {
      const data = (await apiJson(`/proyectos/${proyectoId}/contexto`)) as RespuestaContexto;
      if (typeof data?.texto === 'string') {
        setContexto(data.texto);
      } else if (typeof data?.contexto === 'string') {
        setContexto(data.contexto);
      }
    } catch {
      // Si aún no hay contexto registrado o la API devuelve 404, permanece vacío
    }
  }, [proyectoId]);

  useEffect(() => {
    Promise.all([cargarArchivos(), cargarContexto()]).finally(() => {
      setCargandoInicial(false);
    });
  }, [cargarArchivos, cargarContexto]);

  // S043-P8: «Editar contexto» (desde Reglas) llega con #contexto-de-negocio, pero la sección aparece
  // cuando termina la carga: el navegador ya no la encuentra, así que se baja a ella aquí.
  useEffect(() => {
    if (cargandoInicial || window.location.hash !== `#${ANCLA_EDITOR_CONTEXTO}`) return;
    document.getElementById(ANCLA_EDITOR_CONTEXTO)?.scrollIntoView({ block: "start" });
  }, [cargandoInicial]);

  // Zip, URL de GitHub y código pegado pasan por las mismas etapas (SP8-A18.1). Si algo falla,
  // la etapa donde se cortó se queda a la vista y «Reintentar» manda lo mismo otra vez (A18.2).
  const subir = async (
    ruta: string,
    cuerpo: FormData | string,
    exito: string,
    alTerminar?: () => void,
  ) => {
    setErrorCarga(null);
    setMensajeExito(null);
    let etapa: EtapaSubida = 'subiendo';
    setSubida({ tipo: 'en-curso', etapa });

    try {
      const data = (await enviarConEtapas(`/proyectos/${proyectoId}/${ruta}`, cuerpo, (nueva) => {
        etapa = nueva;
        setSubida({ tipo: 'en-curso', etapa: nueva });
      })) as RespuestaArchivos;
      if (data?.archivos) setArchivos(data.archivos);
      setSubida({ tipo: 'inactiva' });
      setMensajeExito(exito);
      alTerminar?.();
    } catch (err: unknown) {
      setSubida({
        tipo: 'error',
        etapa,
        error: resolverEstadoError(err),
        reintentar: () => void subir(ruta, cuerpo, exito, alTerminar),
      });
    }
  };

  // Subir archivo ZIP (RF-03)
  const handleSubirZip = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!archivoZip) {
      setErrorCarga('Selecciona un archivo .zip para continuar');
      return;
    }

    const formData = new FormData();
    formData.append('archivo', archivoZip);
    await subir('zip', formData, 'Archivo zip procesado correctamente', () => {
      setArchivoZip(null);
      if (entradaZip.current) entradaZip.current.value = '';
    });
  };

  // Cargar repositorio GitHub (RF-04)
  const handleCargarGithub = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!urlGithub.trim()) {
      setErrorCarga('Ingresa la URL del repositorio público');
      return;
    }

    await subir(
      'github',
      JSON.stringify({ url: urlGithub.trim() }),
      'Repositorio descargado y procesado correctamente',
      () => setUrlGithub(''),
    );
  };

  // Pegar código Python (RF-05)
  const handlePegarCodigo = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!codigoPegado.trim()) {
      setErrorCarga('El código no puede estar vacío');
      return;
    }

    await subir(
      'pegado',
      JSON.stringify({
        nombre_archivo: nombreArchivoPegado.trim() || 'main.py',
        codigo: codigoPegado,
      }),
      'Código guardado correctamente',
    );
  };

  // Subir archivo de contexto (.md o .txt)
  const handleSubirArchivoContexto = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const texto = await file.text();
      setContexto(texto);
    }
  };

  // Guardar contexto de negocio con PUT (RF-06, RN-08)
  const handleGuardarContexto = async () => {
    setGuardandoContexto(true);
    setErrorContexto(null);
    setContextoGuardadoMsg(false);
    try {
      await apiJson(`/proyectos/${proyectoId}/contexto`, {
        method: 'PUT',
        body: JSON.stringify({ texto: contexto }),
      });
      setContextoGuardadoMsg(true);
      setTimeout(() => setContextoGuardadoMsg(false), 3000);
    } catch (err: unknown) {
      setErrorContexto(err instanceof Error ? err.message : 'Error al guardar el contexto');
    } finally {
      setGuardandoContexto(false);
    }
  };

  // Proyecto ajeno, inexistente, o sin poder comprobarlo: ningún control de carga ni de análisis (SP5-A17.2)
  if (acceso.tipo !== 'propio') {
    return (
      <main className="min-h-screen bg-fondo text-texto font-sans">
        <PaginaApp ancho="formulario">
          {acceso.tipo === 'verificando' && (
            <div className="space-y-4 py-12">
              {despertando ? <EstadoServidorDespertando /> : null}
              <p className="text-center text-cuerpo text-texto-suave" aria-live="polite">
                Comprobando el proyecto…
              </p>
            </div>
          )}
          {acceso.tipo === 'ajeno' && <ProyectoNoDisponible />}
          {acceso.tipo === 'error' && (
            <>
              <Link href="/proyectos" className="text-meta text-marca hover:text-marca-hover font-medium">
                ← Volver a lista de proyectos
              </Link>
              <Alert estado="error">
                <AlertDescription className="flex w-full items-center justify-between gap-4">
                  <span>No se pudo abrir el proyecto: {acceso.mensaje}</span>
                  <Button variant="secundario" onClick={reintentarAcceso}>
                    Reintentar
                  </Button>
                </AlertDescription>
              </Alert>
            </>
          )}
        </PaginaApp>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-fondo text-texto font-sans">
      <PaginaApp ancho="formulario">

        {/* Encabezado y navegación */}
        <div className="border-b border-borde pb-4">
          <Link href="/proyectos" className="text-meta text-marca hover:text-marca-hover font-medium">
            ← Volver a lista de proyectos
          </Link>
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3 mt-2">
            <div>
              <h1 className="text-h1 font-bold text-marca">Cargar código y contexto</h1>
              <span className="text-meta font-mono text-texto-suave">
                ID: {proyectoId}
              </span>
            </div>
            <div className="flex flex-wrap gap-2">
            <Link
              href={`/proyectos/${proyectoId}/contexto?volver=${encodeURIComponent(`/proyectos/${proyectoId}`)}`}
              className="no-underline border border-borde hover:bg-superficie-suave text-texto px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
            >
              Aceptación de IA
            </Link>
            {/* SP6-A18/A21: entrada a «Reglas de negocio» y «Probar una regla ahora» (antes solo por URL). */}
            <Link
              href={`/proyectos/${proyectoId}/reglas`}
              className="no-underline border border-borde hover:bg-superficie-suave text-texto px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
            >
              Reglas de negocio
            </Link>
            {/* SP8-A32.2: entrada al editor de código del proyecto. */}
            <Link
              href={`/proyectos/${proyectoId}/codigo`}
              className="no-underline border border-borde hover:bg-superficie-suave text-texto px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
            >
              Código
            </Link>
            <Link
              href={`/proyectos/${proyectoId}/analisis`}
              className="no-underline bg-acento hover:bg-acento-hover text-texto-sobre-acento px-4 py-2 rounded-md text-cuerpo font-semibold transition-colors"
            >
              Ir al tablero de análisis ➔
            </Link>
            </div>
          </div>
        </div>

        {cargandoInicial ? (
          <div className="space-y-6" role="status" aria-label="Cargando información del proyecto">
            <Card className="bg-superficie border-borde shadow-sm">
              <CardContent className="p-6 space-y-4">
                <Skeleton className="h-5 w-48" />
                <div className="flex gap-2 border-b border-borde pb-2">
                  <Skeleton className="h-8 w-24" />
                  <Skeleton className="h-8 w-24" />
                  <Skeleton className="h-8 w-24" />
                </div>
                <div className="py-6 space-y-4">
                  <Skeleton className="h-10 w-full" />
                  <Skeleton className="h-9 w-36" />
                </div>
              </CardContent>
            </Card>

            <Card className="bg-superficie border-borde shadow-sm">
              <CardContent className="p-6 space-y-4">
                <Skeleton className="h-5 w-56" />
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-32 w-full" />
                <div className="flex justify-end">
                  <Skeleton className="h-9 w-36" />
                </div>
              </CardContent>
            </Card>
          </div>
        ) : (
          <div className="space-y-6 animar-aparicion">
            {/* SECCIÓN 1: PESTAÑAS DE CARGA DE CÓDIGO (A12.4) */}
        <Card className="bg-superficie border-borde shadow-sm">
          <CardContent className="p-6 space-y-4">
            <h2 className="text-h3 font-semibold text-texto">
              1. Origen del código Python (RN-01)
            </h2>

            <div role="group" aria-label="Origen del código" className="flex border-b border-borde gap-2 text-meta font-medium">
              <button
                type="button"
                aria-pressed={pestanaActiva === 'zip'}
                onClick={() => {
                  setPestanaActiva('zip');
                  setErrorCarga(null);
                }}
                className={`pb-2.5 px-3 border-b-2 transition-colors ${
                  pestanaActiva === 'zip'
                    ? 'border-marca text-marca font-bold'
                    : 'border-transparent text-texto-suave hover:text-texto'
                }`}
              >
                Archivo ZIP (RF-03)
              </button>
              <button
                type="button"
                aria-pressed={pestanaActiva === 'github'}
                onClick={() => {
                  setPestanaActiva('github');
                  setErrorCarga(null);
                }}
                className={`pb-2.5 px-3 border-b-2 transition-colors ${
                  pestanaActiva === 'github'
                    ? 'border-marca text-marca font-bold'
                    : 'border-transparent text-texto-suave hover:text-texto'
                }`}
              >
                Repositorio GitHub (RF-04)
              </button>
              <button
                type="button"
                aria-pressed={pestanaActiva === 'pegar'}
                onClick={() => {
                  setPestanaActiva('pegar');
                  setErrorCarga(null);
                }}
                className={`pb-2.5 px-3 border-b-2 transition-colors ${
                  pestanaActiva === 'pegar'
                    ? 'border-marca text-marca font-bold'
                    : 'border-transparent text-texto-suave hover:text-texto'
                }`}
              >
                Pegar código (RF-05)
              </button>
            </div>

            {errorCarga && (
              <Alert className="bg-error-suave border-error text-error">
                <AlertDescription className="text-meta font-medium">
                  ⚠ {errorCarga}
                </AlertDescription>
              </Alert>
            )}
            {mensajeExito && (
              <Alert className="bg-exito-suave border-exito text-exito">
                <AlertDescription className="flex w-full flex-wrap items-center justify-between gap-3 text-meta font-medium">
                  <span>✔ {mensajeExito}</span>
                  <Button asChild variant="secundario" size="sm">
                    <Link href={`/proyectos/${proyectoId}/analisis`}>Analizar código</Link>
                  </Button>
                </AlertDescription>
              </Alert>
            )}
            {subida.tipo !== 'inactiva' && (
              <div className="space-y-3 rounded-md border border-borde bg-superficie p-4">
                <EstadoProcesando etapa={subida.etapa} totalArchivos={null} />
                {subida.tipo === 'error' && (
                  <EstadoError error={subida.error} onAccion={subida.reintentar} proyectoId={proyectoId} />
                )}
              </div>
            )}

            {pestanaActiva === 'zip' && (
              <form onSubmit={handleSubirZip} className="space-y-4 pt-2">
                <div className="border-2 border-dashed border-borde-control rounded-lg p-6 text-center bg-fondo hover:bg-superficie-suave transition-colors">
                  {/* SP6-A17: el campo nativo decía «Choose File» según el idioma del navegador. Queda
                      oculto pero enfocable; el label con estilo de Button lo abre y muestra el foco. */}
                  <div className="relative flex flex-col items-center justify-center gap-2 sm:flex-row sm:gap-3">
                    <input
                      ref={entradaZip}
                      id="archivo-zip"
                      type="file"
                      accept=".zip"
                      aria-describedby="archivo-zip-elegido ayuda-zip"
                      onChange={(e) => setArchivoZip(e.target.files?.[0] || null)}
                      className="peer sr-only"
                    />
                    <Button
                      asChild
                      variant="secundario"
                      className="cursor-pointer peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-foco"
                    >
                      <label htmlFor="archivo-zip">Elegir archivo .zip</label>
                    </Button>
                    <span
                      id="archivo-zip-elegido"
                      className="max-w-full truncate text-meta text-texto-secundario"
                      title={archivoZip?.name}
                    >
                      {archivoZip ? archivoZip.name : 'Ningún archivo elegido'}
                    </span>
                  </div>
                  <p id="ayuda-zip" className="text-meta text-texto-suave mt-2">
                    {AYUDA_ZIP}
                  </p>
                </div>
                <Button
                  type="submit"
                  disabled={enviando || !archivoZip}
                  aria-busy={enviando}
                  className="bg-acento hover:bg-acento-hover text-texto-sobre-acento font-semibold"
                >
                  {enviando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
                  {enviando ? 'Validando y cargando...' : 'Subir archivo ZIP'}
                </Button>
              </form>
            )}

            {pestanaActiva === 'github' && (
              <div className="space-y-6 pt-2">
              {githubConectado ? (
                <Alert estado="exito" role="status">
                  <AlertDescription>{MENSAJE_GITHUB_CONECTADO}</AlertDescription>
                </Alert>
              ) : null}
              {/* GitHub con tu cuenta (SP5-A11) */}
              <PanelGithub
                proyectoId={proyectoId}
                onCargado={(archivosRepo, repo) => {
                  setArchivos(archivosRepo);
                  setErrorCarga(null);
                  setMensajeExito(`Repositorio ${repo} descargado y procesado correctamente`);
                }}
              />

              <form onSubmit={handleCargarGithub} className="space-y-4 border-t border-borde pt-4">
                <div className="space-y-1.5">
                  <Label htmlFor="url-github" className="text-meta font-medium text-texto">
                    URL del repositorio público de GitHub
                  </Label>
                  <Input
                    id="url-github"
                    type="url"
                    placeholder="https://github.com/usuario/repositorio"
                    value={urlGithub}
                    onChange={(e) => setUrlGithub(e.target.value)}
                    className="bg-fondo border-borde-control text-texto text-cuerpo"
                  />
                </div>
                <Button
                  type="submit"
                  disabled={enviando || !urlGithub}
                  aria-busy={enviando}
                  className="bg-acento hover:bg-acento-hover text-texto-sobre-acento font-semibold"
                >
                  {enviando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
                  {enviando ? 'Descargando y validando...' : 'Descargar desde GitHub'}
                </Button>
              </form>
              </div>
            )}

            {pestanaActiva === 'pegar' && (
              <form onSubmit={handlePegarCodigo} className="space-y-4 pt-2">
                <div className="space-y-1.5">
                  <Label htmlFor="nombre-archivo" className="text-meta font-medium text-texto">
                    Nombre del archivo
                  </Label>
                  <Input
                    id="nombre-archivo"
                    type="text"
                    value={nombreArchivoPegado}
                    onChange={(e) => setNombreArchivoPegado(e.target.value)}
                    className="w-full sm:w-64 bg-fondo border-borde-control text-texto text-cuerpo"
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="codigo-python" className="text-meta font-medium text-texto">
                    Código Python
                  </Label>
                  <Textarea
                    id="codigo-python"
                    rows={8}
                    placeholder="def mi_funcion():&#10;    pass"
                    value={codigoPegado}
                    onChange={(e) => setCodigoPegado(e.target.value)}
                    className="bg-fondo border-borde-control text-texto font-mono text-codigo"
                  />
                </div>
                <Button
                  type="submit"
                  disabled={enviando || !codigoPegado}
                  aria-busy={enviando}
                  className="bg-acento hover:bg-acento-hover text-texto-sobre-acento font-semibold"
                >
                  {enviando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
                  {enviando ? 'Guardando código...' : 'Guardar código pegado'}
                </Button>
              </form>
            )}
          </CardContent>
        </Card>

        {/* SECCIÓN 2: LISTA DE ARCHIVOS Y CONTEXTO (A12.3) */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          <Card className="bg-superficie border-borde shadow-sm">
            <CardContent className="p-5 space-y-3">
              <h2 className="text-h3 font-semibold text-texto">
                Archivos del proyecto ({archivos.length})
              </h2>
              {errorArchivos && (
                <p className="text-meta text-error font-medium">⚠ {errorArchivos}</p>
              )}
              <div
                role="region"
                aria-label="Archivos del proyecto"
                tabIndex={0}
                className="border border-borde rounded-md overflow-hidden max-h-64 overflow-y-auto"
              >
                {archivos.length === 0 ? (
                  <div className="p-4 text-center text-meta text-texto-suave">
                    No hay archivos cargados en este proyecto.
                  </div>
                ) : (
                  <Table>
                    <TableHeader className="bg-superficie-suave border-b border-borde">
                      <TableRow>
                        <TableHead className="text-meta font-semibold text-texto-secundario">Ruta</TableHead>
                        <TableHead className="text-meta font-semibold text-texto-secundario text-right">Líneas</TableHead>
                        <TableHead className="text-meta font-semibold text-texto-secundario text-center">Estado</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {archivos.map((arch, idx) => (
                        <TableRow key={idx} className="hover:bg-superficie-suave">
                          <TableCell className="font-mono text-codigo text-texto truncate max-w-[180px]">
                            {arch.ruta}
                          </TableCell>
                          <TableCell className="text-right text-meta text-texto-secundario">
                            {arch.lineas}
                          </TableCell>
                          <TableCell className="text-center">
                            {arch.analizable ? (
                              <span className="inline-block bg-exito-suave text-exito text-meta px-2 py-0.5 rounded font-medium">
                                Analizable
                              </span>
                            ) : (
                              <span className="inline-block bg-superficie-suave text-texto-suave text-meta px-2 py-0.5 rounded">
                                no analizado
                              </span>
                            )}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                )}
              </div>
            </CardContent>
          </Card>

          <Card id={ANCLA_EDITOR_CONTEXTO} className="bg-superficie border-borde shadow-sm flex flex-col justify-between scroll-mt-20">
            <CardContent className="p-5 space-y-3 flex flex-col justify-between h-full">
              <div>
                <div className="flex justify-between items-center mb-1">
                  <h2 id="titulo-contexto" className="text-h3 font-semibold text-texto">
                    Contexto de negocio (RF-06)
                  </h2>
                  <label className="text-meta text-marca hover:text-marca-hover underline cursor-pointer font-medium has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-foco">
                    Subir .md / .txt
                    {/* sr-only en vez de hidden: así el campo se alcanza con el teclado */}
                    <input
                      type="file"
                      accept=".md,.txt"
                      onChange={handleSubirArchivoContexto}
                      className="sr-only"
                    />
                  </label>
                </div>
                <p id="ayuda-contexto" className="text-meta text-texto-suave mb-2">
                  Opcional (RN-08). Reglas de negocio y requerimientos para que la IA contextualice hallazgos.
                </p>
                <Textarea
                  aria-labelledby="titulo-contexto"
                  aria-describedby="ayuda-contexto"
                  rows={6}
                  value={contexto}
                  onChange={(e) => setContexto(e.target.value)}
                  placeholder="Escribe reglas de negocio o pega la especificación..."
                  className="bg-fondo border-borde-control text-texto text-cuerpo resize-none"
                />
              </div>

              <div className="flex justify-between items-center pt-2">
                {errorContexto && (
                  <span className="text-meta text-error font-medium">⚠ {errorContexto}</span>
                )}
                {contextoGuardadoMsg && (
                  <span className="text-meta text-exito font-medium">✔ Contexto guardado</span>
                )}
                {!errorContexto && !contextoGuardadoMsg && <span />}
                <Button
                  type="button"
                  onClick={handleGuardarContexto}
                  disabled={guardandoContexto}
                  className="bg-acento hover:bg-acento-hover text-texto-sobre-acento font-semibold"
                >
                  {guardandoContexto ? 'Guardando...' : 'Guardar contexto'}
                </Button>
              </div>
            </CardContent>
          </Card>
          </div>
        </div>
      )}

      </PaginaApp>
    </main>
  );
}