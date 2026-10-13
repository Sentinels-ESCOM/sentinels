"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { apiFetch } from "@/lib/api";

// ---------------------------------------------------------------------------
// Tipos: espejo de los esquemas AceptacionIa y Elemento de toribio-api-v0-2.yaml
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

// Estado local de revisión (no viaja a la API).
interface ReviewedElement extends ContextElement {
  accepted: boolean;
}

type ProcessStatus = "idle" | "processing" | "done" | "error";
type SaveStatus = "idle" | "saving" | "saved";

// Elementos simulados para procesamiento provisional de IA (A09.2)
const MOCK_PROCESS_DELAY_MS = 2000;
const SIMULATE_PROVIDER_FAILURE = false;

const MOCK_ELEMENTS: ContextElement[] = [
  {
    id: "E1",
    tipo: "regla_negocio",
    texto: "Un usuario no puede tener más de 10 proyectos activos.",
    frase_origen:
      "cada cuenta puede manejar como máximo diez proyectos al mismo tiempo",
  },
  {
    id: "E2",
    tipo: "requerimiento",
    texto: "El sistema debe permitir cargar código en un archivo zip de hasta 5 MB.",
    frase_origen: "subir el proyecto comprimido, sin pasar de cinco megas",
  },
  {
    id: "E3",
    tipo: "caso_de_uso",
    texto: "El desarrollador solicita la explicación de un hallazgo.",
    frase_origen: "quiero que me explique por qué marcó esa línea como insegura",
  },
  {
    id: "E4",
    tipo: "regla_negocio",
    texto: "Solo el dueño del proyecto puede borrarlo.",
    frase_origen: "nadie más que quien lo creó debería poder eliminarlo",
  },
];

const TYPE_LABELS: Record<ElementType, string> = {
  regla_negocio: "Regla de negocio",
  requerimiento: "Requerimiento",
  caso_de_uso: "Caso de uso",
};

const TYPE_STYLES: Record<ElementType, string> = {
  regla_negocio: "bg-superficie-suave text-marca border border-borde",
  requerimiento: "bg-acento-suave text-marca border border-acento/40",
  caso_de_uso: "bg-superficie text-texto border border-borde",
};

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

// ---------------------------------------------------------------------------
// Página
// ---------------------------------------------------------------------------

export default function ContextReviewPage() {
  const { id: projectId } = useParams<{ id: string }>();

  const [consent, setConsent] = useState<AiConsent>({
    vigente: false,
    proveedor: null,
    uso_de_datos: null,
    otorgada_en: null,
  });
  const [processStatus, setProcessStatus] = useState<ProcessStatus>("idle");
  const [notice, setNotice] = useState<string | null>(null);
  const [elements, setElements] = useState<ReviewedElement[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draftText, setDraftText] = useState("");
  const [saveStatus, setSaveStatus] = useState<SaveStatus>("idle");

  // --- Carga inicial de aceptación (GET /proyectos/{id}/aceptacion-ia) -------
  useEffect(() => {
    if (!projectId) return;
    let isMounted = true;

    async function cargarAceptacion() {
      try {
        const res = await apiFetch(`/proyectos/${projectId}/aceptacion-ia`);
        if (res.ok) {
          const data: AiConsent = await res.json();
          if (isMounted) {
            setConsent(data);
          }
        } else if (res.status === 404) {
          if (isMounted) {
            setNotice("Proyecto no encontrado o sin permisos.");
          }
        }
      } catch (err) {
        console.error("[A09] Error al consultar aceptación de IA:", err);
      }
    }

    cargarAceptacion();
    return () => {
      isMounted = false;
    };
  }, [projectId]);

  // --- Aceptación (POST /proyectos/{id}/aceptacion-ia, RN-09) ----------------
  async function handleAcceptConsent() {
    setNotice(null);
    try {
      const res = await apiFetch(`/proyectos/${projectId}/aceptacion-ia`, {
        method: "POST",
      });
      if (res.ok) {
        const data: AiConsent = await res.json();
        setConsent(data);
      } else {
        const err = await res.json().catch(() => ({}));
        setNotice(err.detail ?? "No se pudo registrar la aceptación.");
      }
    } catch (err) {
      console.error("[A09] Error al otorgar aceptación:", err);
      setNotice("Error de conexión al otorgar la aceptación.");
    }
  }

  // --- Revocación (DELETE /proyectos/{id}/aceptacion-ia) --------------------
  async function handleRevokeConsent() {
    setNotice(null);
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
        setNotice(err.detail ?? "No se pudo revocar la aceptación.");
      }
    } catch (err) {
      console.error("[A09] Error al revocar aceptación:", err);
      setNotice("Error de conexión al revocar la aceptación.");
    }
  }

  // --- Procesamiento -------------------------------------------------------
  async function handleProcess() {
    if (!consent.vigente) {
      // Sin aceptación no se consulta al proveedor (A09.4).
      setNotice(
        "Para procesar el contexto primero acepta que se envíe al proveedor del modelo."
      );
      return;
    }

    setNotice(null);
    setProcessStatus("processing");
    await wait(MOCK_PROCESS_DELAY_MS);

    if (SIMULATE_PROVIDER_FAILURE) {
      setProcessStatus("error");
      setNotice(
        "El proveedor del modelo no respondió. Tu contexto sigue guardado; intenta de nuevo en unos minutos."
      );
      return;
    }

    setElements(MOCK_ELEMENTS.map((el) => ({ ...el, accepted: false })));
    setSaveStatus("idle");
    setProcessStatus("done");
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
        setNotice(err.detail ?? "Error al guardar la lista de elementos.");
      }
    } catch (err) {
      console.error("[A09] Error al guardar elementos:", err);
      setSaveStatus("idle");
      setNotice("Error de conexión al guardar la lista.");
    }
  }

  const isProcessing = processStatus === "processing";
  const acceptedCount = elements.filter((el) => el.accepted).length;

  return (
    <main className="min-h-screen bg-fondo text-texto">
      <div className="mx-auto max-w-4xl px-6 py-12">
        {/* Encabezado */}
        <header className="mb-10">
          <p className="text-sm font-semibold uppercase tracking-wider text-marca">
            Proyecto {projectId}
          </p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-marca">
            Revisión del contexto procesado
          </h1>
          <p className="mt-2 text-texto-suave">
            El modelo propone elementos a partir de tu contexto; tú decides cuáles se quedan.
          </p>
        </header>

        {/* 1. Bloque de aceptación */}
        <section
          aria-labelledby="consent-title"
          className="rounded-2xl border border-borde bg-superficie p-6 shadow-sm"
        >
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h2 id="consent-title" className="text-lg font-semibold text-marca">
                Aceptación para usar IA
              </h2>
              <dl className="mt-3 space-y-1 text-sm">
                <div className="flex gap-2">
                  <dt className="text-texto-suave">Proveedor:</dt>
                  <dd className="font-medium text-texto">{consent.proveedor ?? "Sin definir"}</dd>
                </div>
                <div className="flex gap-2">
                  <dt className="text-texto-suave">Uso de datos:</dt>
                  <dd className="text-texto">{consent.uso_de_datos ?? "Sin información"}</dd>
                </div>
              </dl>
            </div>
            <span
              className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium ${
                consent.vigente
                  ? "border-acento bg-acento-suave text-marca"
                  : "border-media/30 bg-superficie-suave text-media"
              }`}
            >
              <span
                className={`h-2 w-2 rounded-full ${
                  consent.vigente ? "bg-acento" : "bg-media"
                }`}
              />
              {consent.vigente ? "Aceptación vigente" : "Sin aceptación"}
            </span>
          </div>

          {consent.vigente && consent.otorgada_en && (
            <p className="mt-3 text-xs text-texto-suave">
              Otorgada el {new Date(consent.otorgada_en).toLocaleString("es-MX")}
            </p>
          )}

          <div className="mt-5 flex gap-3">
            <button
              id="btn-aceptar-ia"
              type="button"
              onClick={handleAcceptConsent}
              disabled={consent.vigente}
              className="rounded-lg bg-acento px-4 py-2 text-sm font-semibold text-marca shadow-sm transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Aceptar
            </button>
            <button
              id="btn-revocar-ia"
              type="button"
              onClick={handleRevokeConsent}
              disabled={!consent.vigente}
              className="rounded-lg border border-borde bg-superficie px-4 py-2 text-sm font-medium text-texto-suave transition hover:border-critica hover:text-critica disabled:cursor-not-allowed disabled:opacity-40"
            >
              Revocar
            </button>
          </div>
        </section>

        {/* 2. Botón principal */}
        <div className="mt-8 flex flex-col items-start gap-3">
          <button
            id="btn-procesar-ia"
            type="button"
            onClick={handleProcess}
            disabled={isProcessing}
            className="inline-flex items-center gap-2 rounded-xl bg-acento px-6 py-3 font-semibold text-marca shadow-sm transition hover:opacity-95 disabled:cursor-wait disabled:opacity-70"
          >
            {isProcessing && (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-marca/30 border-t-marca" />
            )}
            {isProcessing ? "Procesando..." : "Procesar con IA"}
          </button>

          {notice && (
            <p
              role="alert"
              className="rounded-lg border border-media/40 bg-superficie px-4 py-2 text-sm text-media shadow-sm"
            >
              {notice}
            </p>
          )}
        </div>

        {/* 3. Lista de elementos */}
        {processStatus === "done" && (
          <section aria-labelledby="elements-title" className="mt-10">
            <div className="mb-4 flex items-baseline justify-between">
              <h2 id="elements-title" className="text-lg font-semibold text-marca">
                Elementos propuestos
              </h2>
              <span className="text-sm text-texto-suave">
                {acceptedCount} de {elements.length} aceptados
              </span>
            </div>

            {elements.length === 0 ? (
              <p className="rounded-xl border border-dashed border-borde bg-superficie p-8 text-center text-texto-suave">
                No quedan elementos en la lista.
              </p>
            ) : (
              <ul className="space-y-4">
                {elements.map((el) => (
                  <li
                    key={el.id}
                    className={`rounded-xl border p-5 transition ${
                      el.accepted
                        ? "border-acento bg-acento-suave/40 shadow-sm"
                        : "border-borde bg-superficie hover:border-marca/30"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-xs font-semibold text-texto-suave">
                        {el.id}
                      </span>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${TYPE_STYLES[el.tipo]}`}
                      >
                        {TYPE_LABELS[el.tipo]}
                      </span>
                      {el.accepted && (
                        <span className="text-xs font-semibold text-marca">Aceptado</span>
                      )}
                    </div>

                    {editingId === el.id ? (
                      <textarea
                        id={`txt-editar-${el.id}`}
                        value={draftText}
                        onChange={(e) => setDraftText(e.target.value)}
                        rows={2}
                        className="mt-3 w-full rounded-lg border border-borde bg-superficie p-3 text-sm text-texto focus:border-acento focus:ring-1 focus:ring-acento focus:outline-none"
                      />
                    ) : (
                      <p className="mt-3 text-texto">{el.texto}</p>
                    )}

                    {/* Frase de origen */}
                    <blockquote className="mt-3 rounded-r border-l-2 border-acento bg-superficie-suave/80 py-1.5 pl-3 pr-2 text-sm italic text-texto-suave">
                      <span className="not-italic text-xs font-semibold uppercase tracking-wide text-marca">
                        Frase de origen:{" "}
                      </span>
                      &laquo;{el.frase_origen}&raquo;
                    </blockquote>

                    {/* 4. Controles por elemento */}
                    <div className="mt-4 flex gap-2">
                      {editingId === el.id ? (
                        <button
                          id={`btn-confirmar-${el.id}`}
                          type="button"
                          onClick={() => handleConfirmEdit(el.id)}
                          disabled={draftText.trim() === ""}
                          className="rounded-md bg-acento px-3 py-1.5 text-xs font-semibold text-marca transition hover:opacity-90 disabled:opacity-40"
                        >
                          Listo
                        </button>
                      ) : (
                        <button
                          id={`btn-editar-${el.id}`}
                          type="button"
                          onClick={() => handleStartEdit(el)}
                          className="rounded-md border border-borde bg-superficie px-3 py-1.5 text-xs font-medium text-texto transition hover:border-marca hover:text-marca"
                        >
                          Editar
                        </button>
                      )}
                      <button
                        id={`btn-borrar-${el.id}`}
                        type="button"
                        onClick={() => handleDelete(el.id)}
                        className="rounded-md border border-borde bg-superficie px-3 py-1.5 text-xs font-medium text-texto-suave transition hover:border-critica hover:text-critica"
                      >
                        Borrar
                      </button>
                      <button
                        id={`btn-aceptar-${el.id}`}
                        type="button"
                        onClick={() => handleToggleAccept(el.id)}
                        className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                          el.accepted
                            ? "bg-acento font-semibold text-marca shadow-sm hover:opacity-90"
                            : "border border-borde bg-superficie text-texto hover:border-acento hover:text-marca"
                        }`}
                      >
                        {el.accepted ? "Aceptado" : "Aceptar"}
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            )}

            {/* 5. Guardar */}
            <div className="mt-8 flex items-center justify-end gap-4 border-t border-borde pt-6">
              {saveStatus === "saved" && (
                <span className="text-sm font-semibold text-marca">Lista guardada.</span>
              )}
              <button
                id="btn-guardar-elementos"
                type="button"
                onClick={handleSave}
                disabled={saveStatus === "saving" || editingId !== null}
                className="rounded-xl bg-acento px-6 py-2.5 font-semibold text-marca shadow-sm transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {saveStatus === "saving" ? "Guardando..." : "Guardar lista"}
              </button>
            </div>
          </section>
        )}
      </div>
    </main>
  );
}
