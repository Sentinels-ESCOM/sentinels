"use client";

import Link from "next/link";
import dynamic from "next/dynamic";
import { useParams, usePathname } from "next/navigation";
import { useCallback, useEffect, useMemo, useReducer, useState } from "react";
import { Code, RefreshCw, RotateCcw, Save, X } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { ArbolArchivos } from "@/components/sentinels/arbol-archivos";
import { BadgeSeveridad } from "@/components/sentinels/badge-severidad";
import { Estado } from "@/components/sentinels/estado";
import type { PosicionCursor } from "@/components/sentinels/editor-codemirror";
import { EstadoServidorDespertando } from "@/components/sentinels/indicadores-estado";
import { apiJson, ErrorApi } from "@/lib/api";
import { esperarServidor } from "@/lib/servidor-dormido";
import {
  armarArbol,
  compararConVigente,
  debeAvisarAlSalir,
  guardarArchivo,
  hallazgosPorArchivo,
  hayCambiosSinGuardar,
  leerVersionArchivo,
  lineasCambiadas,
  reducirEditor,
  textoCambiosSinGuardar,
  textoComparacion,
  tieneCambios,
  TEXTO_SALIR,
  type ArchivoProyecto,
} from "@/lib/editor";
import { fechaRelativa } from "@/lib/inicio";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

// Editor de código del proyecto (SP8-A32.2, S033-P5; design/pantallas/sp08/README.md §10 e
// imagenes/editor.png). CodeMirror se carga solo aquí (next/dynamic, ssr: false).
const EditorCodeMirror = dynamic(() => import("@/components/sentinels/editor-codemirror"), {
  ssr: false,
  loading: () => <Skeleton className="h-[420px] w-full rounded-none" />,
});

type Version = { version: number; guardado_en: string; archivos: string[] };
type Carga =
  | { tipo: "cargando" }
  | { tipo: "error"; mensaje: string; noEncontrado: boolean }
  | { tipo: "listo" };

type Aviso = { tipo: "exito" | "error"; texto: string } | null;

export default function PaginaCodigo() {
  const params = useParams();
  const pathname = usePathname();
  const proyectoId = typeof params?.id === "string" ? params.id : "";
  const id = encodeURIComponent(proyectoId);

  const [carga, setCarga] = useState<Carga>({ tipo: "cargando" });
  const [despertando, setDespertando] = useState(false);
  const [nombre, setNombre] = useState("");
  const [archivos, setArchivos] = useState<ArchivoProyecto[]>([]);
  const [hallazgos, setHallazgos] = useState<Hallazgo[]>([]);
  const [analisisEn, setAnalisisEn] = useState<string | null>(null);
  const [versiones, setVersiones] = useState<Version[]>([]);
  const [estado, despachar] = useReducer(reducirEditor, { version: 1, abiertos: [], activo: null, conflicto: null, vista: null });
  const [cursor, setCursor] = useState<PosicionCursor>({ linea: 1, columna: 1 });
  const [irA, setIrA] = useState<{ linea: number; pedido: number } | null>(null);
  const [ocupado, setOcupado] = useState<null | "guardando" | "analizando" | "abriendo">(null);
  const [aviso, setAviso] = useState<Aviso>(null);
  const [verVersiones, setVerVersiones] = useState(false);

  const leerHallazgos = useCallback(async () => {
    try {
      const ultimo = (await apiJson(`/proyectos/${id}/analisis/ultimo`)) as { hallazgos?: Hallazgo[]; creado_en?: string };
      setHallazgos(Array.isArray(ultimo?.hallazgos) ? ultimo.hallazgos : []);
      setAnalisisEn(typeof ultimo?.creado_en === "string" ? ultimo.creado_en : null);
    } catch (error) {
      if (error instanceof ErrorApi && error.status === 404) {
        setHallazgos([]);
        setAnalisisEn(null);
        return;
      }
      throw error;
    }
  }, [id]);

  const leerVersiones = useCallback(async () => {
    const lista = (await apiJson(`/proyectos/${id}/versiones`)) as { versiones?: Version[] };
    setVersiones(Array.isArray(lista?.versiones) ? lista.versiones : []);
  }, [id]);

  // Ver una versión anterior del archivo abierto, en solo lectura (SP9-A20.2). Sirve también para «Reintentar».
  const verVersion = useCallback(
    async (version: number, ruta: string, guardadoEn: string) => {
      setVerVersiones(false);
      despachar({ tipo: "ver_version", version, ruta, guardadoEn });
      const resultado = await leerVersionArchivo(apiJson, { proyectoId, version, ruta });
      despachar({ tipo: "version_leida", version, ruta, resultado });
    },
    [proyectoId],
  );

  const abrir = useCallback(
    async (ruta: string) => {
      if (estado.abiertos.some((a) => a.ruta === ruta)) {
        despachar({ tipo: "activar", ruta });
        return;
      }
      setOcupado("abriendo");
      try {
        const leido = (await apiJson(`/proyectos/${id}/archivos/contenido?ruta=${encodeURIComponent(ruta)}`)) as {
          contenido?: unknown;
        };
        despachar({ tipo: "abrir", ruta, contenido: typeof leido?.contenido === "string" ? leido.contenido : "" });
      } catch (error) {
        setAviso({ tipo: "error", texto: error instanceof Error ? error.message : "No se pudo abrir el archivo." });
      } finally {
        setOcupado(null);
      }
    },
    [estado.abiertos, id],
  );

  // Carga inicial: proyecto, archivos con la versión, hallazgos del último análisis y versiones.
  useEffect(() => {
    if (!proyectoId) return;
    let activo = true;
    (async () => {
      try {
        // S042-P3 (l): a los 5 s avisa que el servidor despierta; a los 90 s queda el error
        const [proyecto, lista] = (await esperarServidor(
          (signal) =>
            Promise.all([
              apiJson(`/proyectos/${id}`, { signal }),
              apiJson(`/proyectos/${id}/archivos`, { signal }),
            ]),
          { alTardar: () => activo && setDespertando(true) },
        )) as [{ nombre?: string }, { archivos?: ArchivoProyecto[]; version?: number }];
        if (!activo) return;
        setNombre(proyecto?.nombre ?? "");
        const archivosLeidos = Array.isArray(lista?.archivos) ? lista.archivos : [];
        setArchivos(archivosLeidos);
        despachar({ tipo: "guardado", ruta: "", version: typeof lista?.version === "number" ? lista.version : 1 });
        await Promise.all([leerHallazgos(), leerVersiones()]);
        if (!activo) return;
        setCarga({ tipo: "listo" });
        const primero = archivosLeidos.find((a) => a.ruta.toLowerCase().endsWith(".py"));
        if (primero) void abrir(primero.ruta);
      } catch (error) {
        if (!activo) return;
        setCarga({
          tipo: "error",
          mensaje: error instanceof Error ? error.message : "No se pudo cargar el código.",
          noEncontrado: error instanceof ErrorApi && error.status === 404,
        });
      }
    })();
    return () => {
      activo = false;
    };
    // Solo al entrar: abrir() cambia con las pestañas.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [proyectoId]);

  const sucio = hayCambiosSinGuardar(estado);

  // Salir con cambios: cerrar o recargar la pestaña (beforeunload) y los enlaces internos.
  useEffect(() => {
    if (!sucio) return;
    const alSalir = (evento: BeforeUnloadEvent) => {
      evento.preventDefault();
      evento.returnValue = "";
    };
    const alClic = (evento: MouseEvent) => {
      const enlace = (evento.target as HTMLElement | null)?.closest?.("a[href]");
      if (!enlace) return;
      if (debeAvisarAlSalir(true, enlace.getAttribute("href"), pathname, window.location.origin) && !window.confirm(TEXTO_SALIR)) {
        evento.preventDefault();
        evento.stopPropagation();
      }
    };
    window.addEventListener("beforeunload", alSalir);
    document.addEventListener("click", alClic, true);
    return () => {
      window.removeEventListener("beforeunload", alSalir);
      document.removeEventListener("click", alClic, true);
    };
  }, [sucio, pathname]);

  const activo = estado.abiertos.find((a) => a.ruta === estado.activo);
  const vista = estado.vista;
  const comparacion = useMemo(
    () => (vista?.carga.tipo === "listo" && activo ? compararConVigente(activo.guardado, vista.carga.contenido) : null),
    [vista, activo],
  );
  const porArchivo = useMemo(() => hallazgosPorArchivo(hallazgos), [hallazgos]);
  const arbol = useMemo(() => armarArbol(archivos), [archivos]);
  const conCambios = useMemo(() => new Set(estado.abiertos.filter(tieneCambios).map((a) => a.ruta)), [estado.abiertos]);
  const rutaActiva = activo?.ruta ?? null;
  const delArchivo = useMemo(
    () => (rutaActiva ? porArchivo.get(rutaActiva)?.hallazgos ?? [] : []),
    [porArchivo, rutaActiva],
  );
  const marcas = useMemo(() => delArchivo.map((h) => ({ linea: h.linea, severidad: h.severidad, regla: h.regla })), [delArchivo]);
  const cambios = useMemo(
    () => (activo ? lineasCambiadas(activo.guardado, activo.actual) : { lineas: [], total: 0 }),
    [activo],
  );

  async function guardar(analizar: boolean) {
    if (!activo) return;
    setAviso(null);
    setOcupado(analizar ? "analizando" : "guardando");
    if (analizar && !tieneCambios(activo)) {
      // Sin cambios no se crea una versión idéntica: solo se vuelve a analizar.
      try {
        await apiJson(`/proyectos/${id}/analisis`, { method: "POST" });
        await leerHallazgos();
        setAviso({ tipo: "exito", texto: `Se analizó la versión ${estado.version}.` });
      } catch (error) {
        setAviso({ tipo: "error", texto: error instanceof Error ? error.message : "No se pudo analizar." });
      }
      setOcupado(null);
      return;
    }
    const resultado = await guardarArchivo(apiJson, {
      proyectoId,
      ruta: activo.ruta,
      contenido: activo.actual,
      version: estado.version,
      analizar,
    });
    if (resultado.tipo === "conflicto") {
      despachar({ tipo: "conflicto", mensaje: resultado.mensaje });
    } else if (resultado.tipo === "error") {
      setAviso({ tipo: "error", texto: resultado.mensaje });
    } else {
      despachar({ tipo: "guardado", ruta: activo.ruta, version: resultado.version });
      try {
        await Promise.all([leerVersiones(), resultado.analizado ? leerHallazgos() : Promise.resolve()]);
      } catch {
        // Lo guardado ya está; si falla la relectura, se ve al recargar.
      }
      setAviso(
        resultado.errorAnalisis
          ? { tipo: "error", texto: `Se guardó la versión ${resultado.version}, pero no se pudo analizar: ${resultado.errorAnalisis}` }
          : {
              tipo: "exito",
              texto: resultado.analizado
                ? `Se guardó la versión ${resultado.version} y se analizó. Los hallazgos ya son los de esta versión.`
                : `Se guardó la versión ${resultado.version}.`,
            },
      );
    }
    setOcupado(null);
  }

  if (carga.tipo === "cargando") {
    return (
      <main className="mx-auto w-full max-w-[1320px] space-y-4 px-4 py-4 sm:px-6" role="status" aria-live="polite">
        <span className="sr-only">Cargando el código del proyecto…</span>
        {despertando ? <EstadoServidorDespertando /> : null}
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-[480px] w-full" />
      </main>
    );
  }

  if (carga.tipo === "error") {
    return (
      <main className="mx-auto w-full max-w-[1320px] space-y-4 px-4 py-4 sm:px-6">
        <h1 className="text-h1 font-semibold text-marca">Código</h1>
        <Alert estado="error">
          <AlertDescription>
            {carga.noEncontrado ? "Este proyecto no existe o no es tuyo." : carga.mensaje}{" "}
            <Link href="/proyectos" className="font-medium text-marca underline">
              Ver proyectos
            </Link>
          </AlertDescription>
        </Alert>
      </main>
    );
  }

  const ultimaVersion = versiones[0];
  const siguiente = estado.version + 1;
  const bloqueado = ocupado !== null || vista !== null;

  return (
    <main className="mx-auto flex w-full max-w-[1320px] flex-col gap-4 px-4 pt-4 pb-8 sm:px-6">
      <nav aria-label="Migas" className="text-meta text-texto-terciario">
        <Link href="/proyectos" className="text-marca underline">
          Proyectos
        </Link>{" "}
        ›{" "}
        <Link href={`/proyectos/${id}`} className="text-marca underline">
          {nombre || "Proyecto"}
        </Link>{" "}
        › <span aria-current="page">Código</span>
      </nav>

      <div className="flex flex-wrap items-end gap-3">
        <div className="min-w-[260px] flex-1">
          <h1 className="text-h1 font-semibold text-marca">Código</h1>
          <p className="mt-1 text-texto-secundario">
            Versión {estado.version}
            {ultimaVersion ? ` · guardada ${fechaRelativa(ultimaVersion.guardado_en)}` : ""} · {archivos.length}{" "}
            {archivos.length === 1 ? "archivo" : "archivos"} ·{" "}
            <button type="button" onClick={() => setVerVersiones(true)} className="font-medium text-marca underline">
              Ver versiones
            </button>
          </p>
        </div>
        <div role="group" aria-label="Acciones del editor" className="flex flex-wrap gap-2">
          <Button
            variant="secundario"
            disabled={!tieneCambios(activo) || bloqueado}
            onClick={() => activo && despachar({ tipo: "descartar", ruta: activo.ruta })}
          >
            <RotateCcw aria-hidden /> Descartar cambios
          </Button>
          <Button variant="secundario" disabled={!tieneCambios(activo) || bloqueado} aria-busy={ocupado === "guardando"} onClick={() => void guardar(false)}>
            <Save aria-hidden /> Guardar versión {siguiente}
          </Button>
          <Button variant="primario" disabled={!activo || bloqueado} aria-busy={ocupado === "analizando"} onClick={() => void guardar(true)}>
            <RefreshCw aria-hidden /> Guardar y analizar
          </Button>
        </div>
      </div>

      <div role="note" className="flex items-start gap-2 rounded-lg border border-borde bg-superficie px-3 py-2.5 text-meta text-texto-secundario">
        <Code aria-hidden className="mt-px size-4 shrink-0 stroke-[1.75] text-texto-terciario" />
        <span>
          Editar aquí <b className="font-medium">no ejecuta tu código</b>. Al guardar se crea una versión nueva y la anterior se
          conserva; los hallazgos se actualizan cuando vuelves a analizar.
        </span>
      </div>

      {ocupado === "guardando" || ocupado === "analizando" ? (
        <Estado estado="analizando" detalle={ocupado === "guardando" ? "Guardando la versión…" : "Guardando y analizando…"} />
      ) : null}
      {estado.conflicto ? (
        <Alert estado="error">
          <AlertDescription>{estado.conflicto}</AlertDescription>
        </Alert>
      ) : null}
      {aviso ? (
        <Alert estado={aviso.tipo === "exito" ? "exito" : "error"}>
          <AlertDescription>{aviso.texto}</AlertDescription>
        </Alert>
      ) : null}

      <div className="flex flex-wrap items-stretch gap-4">
        <div className="min-w-0 flex-[1_1_220px] lg:max-w-[260px]">
          <ArbolArchivos
            nodos={arbol}
            activo={estado.activo}
            conCambios={conCambios}
            resumen={porArchivo}
            onAbrir={(ruta) => void abrir(ruta)}
          />
        </div>

        <section
          aria-label={activo ? `Editor de ${activo.ruta}` : "Editor"}
          className="flex min-w-0 flex-[999_1_520px] flex-col overflow-hidden rounded-xl border border-codigo-borde bg-codigo-fondo"
        >
          <div role="tablist" aria-label="Archivos abiertos" className="flex overflow-x-auto border-b border-codigo-borde">
            {estado.abiertos.map((a) => {
              const elegida = a.ruta === estado.activo;
              return (
                <div key={a.ruta} className="flex items-center">
                  <button
                    type="button"
                    role="tab"
                    aria-selected={elegida}
                    onClick={() => despachar({ tipo: "activar", ruta: a.ruta })}
                    className={
                      "flex h-9 items-center gap-2 border-t-2 px-3.5 font-mono text-codigo focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-foco " +
                      (elegida ? "border-codigo-agregado text-codigo-texto" : "border-transparent text-codigo-numero")
                    }
                  >
                    {a.ruta.split("/").at(-1)}
                    {tieneCambios(a) ? <span aria-label="sin guardar" className="size-2 rounded-full bg-codigo-agregado" /> : null}
                  </button>
                  {!tieneCambios(a) ? (
                    <button
                      type="button"
                      aria-label={`Cerrar ${a.ruta}`}
                      onClick={() => despachar({ tipo: "cerrar", ruta: a.ruta })}
                      className="mr-1 rounded p-1 text-codigo-numero hover:text-codigo-texto focus-visible:outline-2 focus-visible:outline-foco [&_svg]:size-3.5"
                    >
                      <X aria-hidden />
                    </button>
                  ) : null}
                </div>
              );
            })}
          </div>

          {vista ? (
            <div
              role="status"
              className="flex flex-wrap items-center gap-x-3 gap-y-2 border-b border-codigo-borde px-3 py-2 text-meta text-codigo-texto"
            >
              <span className="font-medium">
                Versión {vista.version} · guardada {fechaRelativa(vista.guardadoEn)} · solo lectura
              </span>
              {comparacion ? <span className="text-codigo-numero">{textoComparacion(comparacion.total, estado.version)}</span> : null}
              <Button variant="secundario" className="ml-auto" onClick={() => despachar({ tipo: "volver" })}>
                Volver a la actual
              </Button>
            </div>
          ) : null}

          <div className="min-h-[420px] flex-1">
            {vista && vista.carga.tipo === "cargando" ? (
              <div role="status" aria-live="polite" className="p-4">
                <span className="sr-only">Cargando la versión {vista.version}…</span>
                <Skeleton className="h-[380px] w-full rounded-none" />
              </div>
            ) : vista && vista.carga.tipo === "error" ? (
              <div className="space-y-3 p-4">
                <Alert estado="error">
                  <AlertDescription>{vista.carga.mensaje}</AlertDescription>
                </Alert>
                <Button variant="secundario" onClick={() => void verVersion(vista.version, vista.ruta, vista.guardadoEn)}>
                  <RefreshCw aria-hidden /> Reintentar
                </Button>
              </div>
            ) : vista && vista.carga.tipo === "sin_archivo" ? (
              <p className="p-6 text-codigo-numero">Esta versión no tiene este archivo.</p>
            ) : vista && vista.carga.tipo === "listo" ? (
              <EditorCodeMirror
                key={`version-${vista.version}-${vista.ruta}`}
                valor={vista.carga.contenido}
                etiqueta={`Versión ${vista.version} de ${vista.ruta}, solo lectura`}
                marcas={[]}
                cambiadas={comparacion?.lineas ?? []}
                irA={null}
                soloLectura
                onCambio={() => {}}
                onCursor={setCursor}
              />
            ) : activo ? (
              <EditorCodeMirror
                key={activo.ruta}
                valor={activo.actual}
                etiqueta={`Código de ${activo.ruta}`}
                marcas={marcas}
                cambiadas={cambios.lineas}
                irA={irA}
                onCambio={(texto) => despachar({ tipo: "editar", ruta: activo.ruta, contenido: texto })}
                onCursor={setCursor}
              />
            ) : (
              <p className="p-6 text-codigo-numero">
                {ocupado === "abriendo" ? "Abriendo el archivo…" : "Elige un archivo .py del árbol para abrirlo."}
              </p>
            )}
          </div>

          <div className="flex min-h-7 flex-wrap items-center gap-4 border-t border-codigo-borde px-3 font-mono text-meta text-codigo-numero">
            <span>Python</span>
            <span>UTF-8</span>
            <span>
              Lín. {cursor.linea}, col. {cursor.columna}
            </span>
            {vista ? (
              <span>Versión {vista.version} · solo lectura</span>
            ) : cambios.total > 0 ? (
              <span className="text-codigo-agregado">● {textoCambiosSinGuardar(cambios.total)}</span>
            ) : null}
            <span className="ml-auto">
              {delArchivo.length} {delArchivo.length === 1 ? "hallazgo" : "hallazgos"} en este archivo
            </span>
          </div>
        </section>

        <aside
          aria-labelledby="titulo-hallazgos-archivo"
          className="flex-[1_1_260px] self-start overflow-hidden rounded-xl border border-borde bg-superficie lg:max-w-[320px]"
        >
          <div className="flex h-12 items-center px-3">
            <h2 id="titulo-hallazgos-archivo" className="text-cuerpo font-semibold text-texto">
              Hallazgos en este archivo
            </h2>
          </div>
          {delArchivo.length === 0 ? (
            <p className="border-t border-borde px-3 py-2.5 text-meta text-texto-terciario">Sin hallazgos en este archivo.</p>
          ) : (
            <ul>
              {delArchivo.map((h) => (
                <li key={h.id}>
                  <button
                    type="button"
                    onClick={() => setIrA({ linea: h.linea, pedido: Date.now() })}
                    className="flex w-full flex-col gap-1 border-t border-borde px-3 py-2.5 text-left text-texto hover:bg-superficie-suave focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-foco"
                  >
                    <span className="flex items-center gap-2">
                      <BadgeSeveridad nivel={h.severidad} />
                      <span className="font-mono text-meta text-texto-terciario">
                        línea {h.linea} · {h.regla}
                      </span>
                    </span>
                    <span>{h.mensaje}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
          <p className="border-t border-borde px-3 py-2.5 text-meta text-texto-terciario">
            {analisisEn ? `Del último análisis (${fechaRelativa(analisisEn)}).` : "Todavía no hay un análisis."} Al hacer clic se va
            a la línea.
          </p>
        </aside>
      </div>

      <Dialog open={verVersiones} onOpenChange={setVerVersiones}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Versiones del código</DialogTitle>
            <DialogDescription>
              La versión vigente es la {estado.version}. Cada guardado desde el editor conserva aquí lo que había antes.{" "}
              {rutaActiva
                ? `«Ver» abre ${rutaActiva} como estaba en esa versión, en solo lectura.`
                : "Abre un archivo para ver cómo estaba en cada versión."}
            </DialogDescription>
          </DialogHeader>
          {versiones.length === 0 ? (
            <p className="text-texto-secundario">Todavía no hay versiones guardadas desde el editor.</p>
          ) : (
            <ul className="max-h-80 overflow-y-auto">
              {versiones.map((v) => (
                <li key={v.version} className="flex gap-3 border-t border-borde py-2">
                  <span className="w-24 shrink-0 font-medium">Versión {v.version}</span>
                  <span className="min-w-0 flex-1 truncate font-mono text-meta text-texto-terciario">{v.archivos.join(", ")}</span>
                  <span className="text-meta whitespace-nowrap text-texto-terciario">{fechaRelativa(v.guardado_en)}</span>
                  {rutaActiva ? (
                    v.archivos.includes(rutaActiva) ? (
                      <Button
                        variant="secundario"
                        aria-label={`Ver la versión ${v.version} de ${rutaActiva}`}
                        onClick={() => void verVersion(v.version, rutaActiva, v.guardado_en)}
                      >
                        Ver
                      </Button>
                    ) : (
                      <span className="text-meta whitespace-nowrap text-texto-terciario">No tiene este archivo</span>
                    )
                  ) : null}
                </li>
              ))}
            </ul>
          )}
        </DialogContent>
      </Dialog>
    </main>
  );
}
