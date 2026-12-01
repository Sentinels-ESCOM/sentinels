"use client";

import { Suspense, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { AlertCircle, CircleCheck, Info, Loader2 } from "lucide-react";

import { apiFetch } from "@/lib/api";
import { avisarConsultaIa } from "@/lib/cuota-ia";
import { TEXTO_ACEPTACION_POR_PROYECTO } from "@/lib/explicaciones";
import { extraerMensajeError } from "@/lib/error-lector";
import { cn } from "@/lib/utils";
import { sanitizarRutaRetorno, obtenerTextoRetorno } from "@/lib/navegacion";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import {
  Card,
  CardAction,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import {
  BotonesAceptacionIa,
  EstadoAceptacionIa,
  type AccionAceptacion,
  type CargaAceptacion,
} from "@/components/sentinels/aceptacion-ia";
import { ConsumoIa } from "@/components/sentinels/consumo-ia";
import { PaginaApp } from "@/components/sentinels/pagina-app";

// ---------------------------------------------------------------------------
// Tipos: contrato de AceptacionIa y Elemento (toribio-api-v0-2.yaml, SP4-A21)
// ---------------------------------------------------------------------------

type ElementType = "regla_negocio" | "requerimiento" | "caso_de_uso";

interface AiConsent {
  vigente: boolean;
  proveedor: string | null;
  uso_de_datos: string | null;
  otorgada_en: string | null;
}

interface ContextElement {
  id: string;
  tipo: ElementType;
  texto: string;
  frase_origen: string;
}

// Estado local de revisión interactiva.
interface ReviewedElement extends ContextElement {
  accepted: boolean;
}

type ProcessStatus = "idle" | "processing" | "done" | "error";
type SaveStatus = "idle" | "saving" | "saved";

interface AvisoEstado {
  mensaje: string;
  tipo: "aviso" | "error" | "info" | "exito";
}

const TYPE_LABELS: Record<ElementType, string> = {
  regla_negocio: "Regla de negocio",
  requerimiento: "Requerimiento",
  caso_de_uso: "Caso de uso",
};

// ---------------------------------------------------------------------------
// Página de Revisión de Contexto
// ---------------------------------------------------------------------------

function ContextReviewContent() {
  const { id: projectId } = useParams<{ id: string }>();
  const router = useRouter();
  const searchParams = useSearchParams();
  const volverParam = searchParams.get("volver");
  const fallbackRetorno = projectId ? `/proyectos/${projectId}` : "/proyectos";
  const rutaRetorno = sanitizarRutaRetorno(volverParam, fallbackRetorno);
  const textoRetorno = obtenerTextoRetorno(rutaRetorno);

  const [consent, setConsent] = useState<AiConsent>({
    vigente: false,
    proveedor: null,
    uso_de_datos: null,
    otorgada_en: null,
  });
  // S042-P3 (j): la consulta inicial y las dos acciones tienen su estado a la vista
  const [cargaAceptacion, setCargaAceptacion] = useState<CargaAceptacion>("cargando");
  const [accionAceptacion, setAccionAceptacion] = useState<AccionAceptacion>(null);
  const [processStatus, setProcessStatus] = useState<ProcessStatus>("idle");
  const [notice, setNotice] = useState<AvisoEstado | null>(null);
  const [elements, setElements] = useState<ReviewedElement[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draftText, setDraftText] = useState("");
  const [saveStatus, setSaveStatus] = useState<SaveStatus>("idle");

  // --- Carga inicial de aceptación (GET /proyectos/{id}/aceptacion-ia) -------
  const cargarAceptacion = useCallback(
    async (sigueMontado: () => boolean = () => true) => {
      setCargaAceptacion("cargando");
      try {
        const res = await apiFetch(`/proyectos/${projectId}/aceptacion-ia`);
        if (!sigueMontado()) return;
        if (res.ok) {
          const data: AiConsent = await res.json();
          if (!sigueMontado()) return;
          setConsent(data);
          setCargaAceptacion("lista");
          return;
        }
        if (res.status === 404) {
          setNotice({
            mensaje: "Proyecto no encontrado o sin permisos.",
            tipo: "error",
          });
        }
        setCargaAceptacion("error");
      } catch {
        // Sin conexión o sin sesión: el error queda a la vista con «Reintentar»
        if (sigueMontado()) setCargaAceptacion("error");
      }
    },
    [projectId],
  );

  useEffect(() => {
    if (!projectId) return;
    let isMounted = true;
    void cargarAceptacion(() => isMounted);
    return () => {
      isMounted = false;
    };
  }, [projectId, cargarAceptacion]);

  // --- Aceptación (POST /proyectos/{id}/aceptacion-ia, RN-09) ----------------
  async function handleAcceptConsent() {
    if (accionAceptacion) return;
    setNotice(null);
    setAccionAceptacion("aceptando");
    try {
      const res = await apiFetch(`/proyectos/${projectId}/aceptacion-ia`, {
        method: "POST",
      });
      if (res.ok) {
        const data: AiConsent = await res.json();
        setConsent(data);
        // Se llegó desde un hallazgo o el tablero (SP7-A20.1): la persona ya aceptó, se regresa allá.
        if (volverParam) {
          router.push(rutaRetorno);
          return;
        }
        setNotice({
          mensaje: "Aceptación registrada. Ya puedes volver al proyecto o procesar el contexto con IA.",
          tipo: "exito",
        });
      } else {
        const err = await res.json().catch(() => ({}));
        setNotice({
          mensaje: extraerMensajeError(err, "No se pudo registrar la aceptación."),
          tipo: "error",
        });
      }
    } catch {
      setNotice({
        mensaje: "Error de conexión al otorgar la aceptación.",
        tipo: "error",
      });
    } finally {
      setAccionAceptacion(null);
    }
  }

  // --- Revocación (DELETE /proyectos/{id}/aceptacion-ia) --------------------
  async function handleRevokeConsent() {
    if (accionAceptacion) return;
    setNotice(null);
    setAccionAceptacion("revocando");
    try {
      const res = await apiFetch(`/proyectos/${projectId}/aceptacion-ia`, {
        method: "DELETE",
      });
      if (res.ok || res.status === 204) {
        setConsent((prev) => ({
          ...prev,
          vigente: false,
          otorgada_en: null,
        }));
      } else {
        const err = await res.json().catch(() => ({}));
        setNotice({
          mensaje: extraerMensajeError(err, "No se pudo revocar la aceptación."),
          tipo: "error",
        });
      }
    } catch {
      setNotice({
        mensaje: "Error de conexión al revocar la aceptación.",
        tipo: "error",
      });
    } finally {
      setAccionAceptacion(null);
    }
  }

  // --- Procesamiento real con IA (POST /proyectos/{id}/contexto/procesar) ---
  async function handleProcess() {
    if (!consent.vigente) {
      setNotice({
        mensaje: "Para procesar el contexto primero acepta que se envíe al proveedor del modelo.",
        tipo: "aviso",
      });
      return;
    }

    setNotice(null);
    setProcessStatus("processing");

    try {
      const res = await apiFetch(`/proyectos/${projectId}/contexto/procesar`, {
        method: "POST",
      });
      avisarConsultaIa();

      if (res.ok) {
        const data = await res.json();
        const nuevosElementos: ReviewedElement[] = (data.elementos || []).map(
          (el: ContextElement) => ({
            ...el,
            accepted: false,
          })
        );
        setElements(nuevosElementos);
        setSaveStatus("idle");
        setProcessStatus("done");
        if (nuevosElementos.length === 0) {
          setNotice({
            mensaje: "El modelo no identificó reglas, requerimientos ni casos de uso en el texto.",
            tipo: "info",
          });
        }
      } else {
        setProcessStatus("error");
        const err = await res.json().catch(() => ({}));
        if (res.status === 403) {
          setNotice({
            mensaje: `Para usar la IA primero acepta el envío al proveedor. ${TEXTO_ACEPTACION_POR_PROYECTO}`,
            tipo: "aviso",
          });
        } else if (res.status === 429) {
          setNotice({
            mensaje: "Llegaste al límite de hoy; intenta mañana.",
            tipo: "aviso",
          });
        } else if (res.status === 422) {
          setNotice({
            mensaje: extraerMensajeError(err, "Primero guarda el contexto del proyecto."),
            tipo: "aviso",
          });
        } else if (res.status === 503) {
          setNotice({
            mensaje: extraerMensajeError(
              err,
              "El proveedor del modelo no respondió. Tu contexto sigue guardado; intenta de nuevo en unos minutos."
            ),
            tipo: "error",
          });
        } else {
          setNotice({
            mensaje: extraerMensajeError(err, "No se pudo procesar el contexto."),
            tipo: "error",
          });
        }
      }
    } catch {
      setProcessStatus("error");
      setNotice({
        mensaje: "Error de conexión al procesar el contexto con IA.",
        tipo: "error",
      });
    }
  }

  // --- Acciones por elemento ----------------------------------------------
  function handleStartEdit(element: ReviewedElement) {
    setEditingId(element.id);
    setDraftText(element.texto);
  }

  function handleConfirmEdit(elementId: string) {
    setElements((prev) =>
      prev.map((el) => (el.id === elementId ? { ...el, texto: draftText.trim() } : el))
    );
    setEditingId(null);
    setSaveStatus("idle");
  }

  function handleDelete(elementId: string) {
    setElements((prev) => prev.filter((el) => el.id !== elementId));
    setSaveStatus("idle");
  }

  function handleToggleAccept(elementId: string) {
    setElements((prev) =>
      prev.map((el) => (el.id === elementId ? { ...el, accepted: !el.accepted } : el))
    );
    setSaveStatus("idle");
  }

  // --- Guardar (PUT /proyectos/{id}/contexto/elementos) ---------------------
  async function handleSave() {
    const payload = {
      elementos: elements.map(({ id, tipo, texto, frase_origen }) => ({
        id,
        tipo,
        texto,
        frase_origen,
      })),
    };
    setSaveStatus("saving");
    try {
      const res = await apiFetch(`/proyectos/${projectId}/contexto/elementos`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      if (res.ok) {
        setSaveStatus("saved");
      } else {
        setSaveStatus("idle");
        const err = await res.json().catch(() => ({}));
        setNotice({
          mensaje: extraerMensajeError(err, "Error al guardar la lista de elementos."),
          tipo: "error",
        });
      }
    } catch {
      setSaveStatus("idle");
      setNotice({
        mensaje: "Error de conexión al guardar la lista.",
        tipo: "error",
      });
    }
  }

  const isProcessing = processStatus === "processing";
  const acceptedCount = elements.filter((el) => el.accepted).length;

  return (
    <div className="min-h-dvh bg-fondo text-texto font-sans">
      <PaginaApp ancho="formulario">
        {/* Encabezado */}
        <header className="mb-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-meta font-semibold uppercase tracking-wider text-marca">
                Proyecto {projectId}
              </p>
              <h1 className="mt-1 text-h1 font-bold tracking-tight text-marca">
                Revisión del contexto procesado
              </h1>
            </div>
            {consent.vigente && (
              <Button
                id="btn-volver-arriba"
                variant="secundario"
                size="sm"
                asChild
              >
                <Link href={rutaRetorno}>
                  ← {textoRetorno}
                </Link>
              </Button>
            )}
          </div>
          <p className="mt-2 text-cuerpo text-texto-secundario">
            El modelo propone elementos a partir de tu contexto; tú decides cuáles se quedan.
          </p>
        </header>

        {/* 1. Bloque de aceptación */}
        <Card aria-labelledby="consent-title">
          <CardHeader>
            <CardTitle id="consent-title">Aceptación para usar IA</CardTitle>
            <CardAction>
              {/* Mientras no se lee la aceptación no se afirma «Sin aceptación» */}
              {cargaAceptacion === "lista" ? (
                <Badge
                  variant={consent.vigente ? "marca" : "neutro"}
                  className="gap-1.5"
                >
                  <span
                    className={cn(
                      "size-2 rounded-full",
                      consent.vigente ? "bg-marca" : "bg-texto-terciario"
                    )}
                    aria-hidden="true"
                  />
                  {consent.vigente ? "Aceptación vigente" : "Sin aceptación"}
                </Badge>
              ) : null}
            </CardAction>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-cuerpo text-texto">{TEXTO_ACEPTACION_POR_PROYECTO}</p>
            <EstadoAceptacionIa carga={cargaAceptacion} onReintentar={() => void cargarAceptacion()} />
            <dl className="grid gap-2 text-cuerpo">
              <div className="flex gap-2">
                <dt className="text-texto-secundario">Proveedor:</dt>
                <dd className="font-medium text-texto">{consent.proveedor ?? "Sin definir"}</dd>
              </div>
              <div className="flex gap-2">
                <dt className="text-texto-secundario">Uso de datos:</dt>
                <dd className="text-texto">{consent.uso_de_datos ?? "Sin información"}</dd>
              </div>
            </dl>
            {consent.vigente && consent.otorgada_en && (
              <p className="text-meta text-texto-secundario">
                Otorgada el {new Date(consent.otorgada_en).toLocaleString("es-MX")}
              </p>
            )}
          </CardContent>
          <CardFooter className="flex flex-wrap items-center gap-3">
            <BotonesAceptacionIa
              vigente={consent.vigente}
              carga={cargaAceptacion}
              enCurso={accionAceptacion}
              onAceptar={handleAcceptConsent}
              onRevocar={handleRevokeConsent}
            />
            {consent.vigente && (
              <Button
                id="btn-volver-origen"
                variant="secundario"
                asChild
              >
                <Link href={rutaRetorno}>
                  {textoRetorno} ➔
                </Link>
              </Button>
            )}
          </CardFooter>
        </Card>

        {/* 2. Botón principal */}
        <div className="mt-8 flex flex-col items-start gap-4">
          <Button
            id="btn-procesar-ia"
            type="button"
            variant="primario"
            onClick={handleProcess}
            disabled={isProcessing}
            aria-busy={isProcessing}
            className="h-10 px-6 font-semibold"
          >
            {isProcessing && <Loader2 className="size-4 animate-spin" aria-hidden="true" />}
            {isProcessing ? "Procesando con IA..." : "Procesar con IA"}
          </Button>
          <ConsumoIa />

          {notice && (
            <Alert
              estado={notice.tipo}
              role={notice.tipo === "error" ? "alert" : "status"}
              className="max-w-2xl"
            >
              {notice.tipo === "error" ? (
                <AlertCircle aria-hidden="true" />
              ) : notice.tipo === "exito" ? (
                <CircleCheck aria-hidden="true" />
              ) : (
                <Info aria-hidden="true" />
              )}
              <AlertDescription>{notice.mensaje}</AlertDescription>
            </Alert>
          )}
        </div>

        {/* 3. Lista de elementos */}
        {processStatus === "done" && (
          <section aria-labelledby="elements-title" className="mt-10">
            <div className="mb-4 flex items-baseline justify-between">
              <h2 id="elements-title" className="text-h2 font-semibold text-marca">
                Elementos propuestos
              </h2>
              <span className="text-cuerpo text-texto-secundario">
                {acceptedCount} de {elements.length} aceptados
              </span>
            </div>

            {elements.length === 0 ? (
              <div className="rounded-lg border border-dashed border-borde bg-superficie p-8 text-center text-cuerpo text-texto-secundario">
                No hay elementos propuestos en la lista.
              </div>
            ) : (
              <ul className="space-y-4">
                {elements.map((el) => (
                  <li key={el.id}>
                    <Card
                      className={cn(
                        "transition-colors",
                        el.accepted && "border-marca bg-marca-suave/30"
                      )}
                    >
                      <CardHeader className="justify-between">
                        <div className="flex items-center gap-3">
                          <span className="font-mono text-meta font-semibold text-texto-secundario">
                            {el.id}
                          </span>
                          <Badge
                            variant={
                              el.tipo === "regla_negocio"
                                ? "marca"
                                : el.tipo === "requerimiento"
                                ? "contorno"
                                : "neutro"
                            }
                          >
                            {TYPE_LABELS[el.tipo] ?? el.tipo}
                          </Badge>
                          {el.accepted && (
                            <span className="text-meta font-semibold text-marca">
                              Aceptado
                            </span>
                          )}
                        </div>
                      </CardHeader>

                      <CardContent className="space-y-3 pt-3">
                        {editingId === el.id ? (
                          <Textarea
                            id={`txt-editar-${el.id}`}
                            value={draftText}
                            onChange={(e) => setDraftText(e.target.value)}
                            rows={2}
                            className="w-full"
                          />
                        ) : (
                          <p className="text-cuerpo text-texto">{el.texto}</p>
                        )}

                        {/* Frase de origen */}
                        <blockquote className="rounded-r-md border-l-2 border-marca bg-superficie-suave p-3 text-cuerpo italic text-texto-secundario">
                          <span className="not-italic text-meta font-semibold uppercase tracking-wide text-marca">
                            Frase de origen:{" "}
                          </span>
                          «{el.frase_origen}»
                        </blockquote>
                      </CardContent>

                      <CardFooter className="gap-2">
                        {editingId === el.id ? (
                          <Button
                            id={`btn-confirmar-${el.id}`}
                            type="button"
                            variant="primario"
                            size="sm"
                            onClick={() => handleConfirmEdit(el.id)}
                            disabled={draftText.trim() === ""}
                          >
                            Listo
                          </Button>
                        ) : (
                          <Button
                            id={`btn-editar-${el.id}`}
                            type="button"
                            variant="secundario"
                            size="sm"
                            onClick={() => handleStartEdit(el)}
                          >
                            Editar
                          </Button>
                        )}
                        <Button
                          id={`btn-borrar-${el.id}`}
                          type="button"
                          variant="secundario"
                          size="sm"
                          onClick={() => handleDelete(el.id)}
                        >
                          Borrar
                        </Button>
                        <Button
                          id={`btn-aceptar-${el.id}`}
                          type="button"
                          variant={el.accepted ? "primario" : "secundario"}
                          size="sm"
                          onClick={() => handleToggleAccept(el.id)}
                        >
                          {el.accepted ? "Aceptado" : "Aceptar"}
                        </Button>
                      </CardFooter>
                    </Card>
                  </li>
                ))}
              </ul>
            )}

            {/* 5. Guardar */}
            <div className="mt-8 flex items-center justify-end gap-4 border-t border-borde pt-6">
              {saveStatus === "saved" && (
                <Alert estado="exito" className="w-auto py-1 px-3">
                  <CircleCheck aria-hidden="true" />
                  <AlertDescription className="text-meta font-medium">Lista guardada.</AlertDescription>
                </Alert>
              )}
              <Button
                id="btn-guardar-elementos"
                type="button"
                variant="primario"
                onClick={handleSave}
                disabled={saveStatus === "saving" || editingId !== null}
                aria-busy={saveStatus === "saving"}
              >
                {saveStatus === "saving" && (
                  <Loader2 className="size-4 animate-spin" aria-hidden="true" />
                )}
                {saveStatus === "saving" ? "Guardando..." : "Guardar lista"}
              </Button>
            </div>
          </section>
        )}
      </PaginaApp>
    </div>
  );
}

export default function ContextReviewPage() {
  return (
    <Suspense fallback={<div className="min-h-dvh bg-fondo" />}>
      <ContextReviewContent />
    </Suspense>
  );
}
