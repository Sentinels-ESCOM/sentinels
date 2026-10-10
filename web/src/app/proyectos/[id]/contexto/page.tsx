"use client";

import { useState } from "react";
import { useParams } from "next/navigation";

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

// ---------------------------------------------------------------------------
// Datos simulados (se sustituyen por api.ts de Yorch cuando existan los endpoints)
// ---------------------------------------------------------------------------

const MOCK_PROVIDER = "Gemini Flash-Lite";
const MOCK_DATA_USAGE =
  "El proveedor no usa el contenido enviado para entrenar sus modelos.";
const MOCK_PROCESS_DELAY_MS = 2000;
// Cambiar a true para revisar el aviso de proveedor caído (A09.4).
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
  regla_negocio: "bg-violet-500/15 text-violet-300 ring-violet-500/30",
  requerimiento: "bg-sky-500/15 text-sky-300 ring-sky-500/30",
  caso_de_uso: "bg-emerald-500/15 text-emerald-300 ring-emerald-500/30",
};

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

// ---------------------------------------------------------------------------
// Página
// ---------------------------------------------------------------------------

export default function ContextReviewPage() {
  const { id: projectId } = useParams<{ id: string }>();

  const [consent, setConsent] = useState<AiConsent>({
    vigente: false,
    proveedor: MOCK_PROVIDER,
    uso_de_datos: MOCK_DATA_USAGE,
    otorgada_en: null,
  });
  const [processStatus, setProcessStatus] = useState<ProcessStatus>("idle");
  const [notice, setNotice] = useState<string | null>(null);
  const [elements, setElements] = useState<ReviewedElement[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draftText, setDraftText] = useState("");
  const [saveStatus, setSaveStatus] = useState<SaveStatus>("idle");

  // --- Aceptación (RN-09) --------------------------------------------------

  function handleAcceptConsent() {
    // TODO: POST /proyectos/{id}/aceptacion-ia
    console.log("[A09] Otorgar aceptación", { projectId });
    setConsent((prev) => ({
      ...prev,
      vigente: true,
      otorgada_en: new Date().toISOString(),
    }));
    setNotice(null);
  }

  function handleRevokeConsent() {
    // TODO: DELETE /proyectos/{id}/aceptacion-ia
    console.log("[A09] Revocar aceptación", { projectId });
    setConsent((prev) => ({ ...prev, vigente: false, otorgada_en: null }));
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
    // TODO: POST /proyectos/{id}/contexto/procesar
    console.log("[A09] Procesar contexto", { projectId });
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
    console.log("[A09] Editar elemento", element.id);
    setEditingId(element.id);
    setDraftText(element.texto);
  }

  function handleConfirmEdit(elementId: string) {
    console.log("[A09] Guardar edición", { id: elementId, texto: draftText });
    setElements((prev) =>
      prev.map((el) => (el.id === elementId ? { ...el, texto: draftText.trim() } : el))
    );
    setEditingId(null);
    setSaveStatus("idle");
  }

  function handleDelete(elementId: string) {
    console.log("[A09] Borrar elemento", elementId);
    setElements((prev) => prev.filter((el) => el.id !== elementId));
    setSaveStatus("idle");
  }

  function handleToggleAccept(elementId: string) {
    console.log("[A09] Aceptar elemento", elementId);
    setElements((prev) =>
      prev.map((el) => (el.id === elementId ? { ...el, accepted: !el.accepted } : el))
    );
    setSaveStatus("idle");
  }

  // --- Guardar -------------------------------------------------------------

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
    // TODO: PUT /proyectos/{id}/contexto/elementos
    console.log("[A09] Guardar lista revisada", { projectId, payload });
    await wait(600);
    setSaveStatus("saved");
  }

  const isProcessing = processStatus === "processing";
  const acceptedCount = elements.filter((el) => el.accepted).length;

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-4xl px-6 py-12">
        {/* Encabezado */}
        <header className="mb-10">
          <p className="text-sm font-medium uppercase tracking-widest text-indigo-400">
            Proyecto {projectId}
          </p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight">
            Revisión del contexto procesado
          </h1>
          <p className="mt-2 text-slate-400">
            El modelo propone elementos a partir de tu contexto; tú decides cuáles se quedan.
          </p>
        </header>

        {/* 1. Bloque de aceptación */}
        <section
          aria-labelledby="consent-title"
          className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6 shadow-lg shadow-black/20"
        >
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h2 id="consent-title" className="text-lg font-semibold">
                Aceptación para usar IA
              </h2>
              <dl className="mt-3 space-y-1 text-sm">
                <div className="flex gap-2">
                  <dt className="text-slate-400">Proveedor:</dt>
                  <dd className="font-medium">{consent.proveedor ?? "Sin definir"}</dd>
                </div>
                <div className="flex gap-2">
                  <dt className="text-slate-400">Uso de datos:</dt>
                  <dd>{consent.uso_de_datos ?? "Sin información"}</dd>
                </div>
              </dl>
            </div>
            <span
              className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium ring-1 ${
                consent.vigente
                  ? "bg-emerald-500/15 text-emerald-300 ring-emerald-500/30"
                  : "bg-amber-500/15 text-amber-300 ring-amber-500/30"
              }`}
            >
              <span
                className={`h-2 w-2 rounded-full ${
                  consent.vigente ? "bg-emerald-400" : "bg-amber-400"
                }`}
              />
              {consent.vigente ? "Aceptación vigente" : "Sin aceptación"}
            </span>
          </div>

          {consent.vigente && consent.otorgada_en && (
            <p className="mt-3 text-xs text-slate-500">
              Otorgada el {new Date(consent.otorgada_en).toLocaleString("es-MX")}
            </p>
          )}

          <div className="mt-5 flex gap-3">
            <button
              id="btn-aceptar-ia"
              type="button"
              onClick={handleAcceptConsent}
              disabled={consent.vigente}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Aceptar
            </button>
            <button
              id="btn-revocar-ia"
              type="button"
              onClick={handleRevokeConsent}
              disabled={!consent.vigente}
              className="rounded-lg border border-slate-700 px-4 py-2 text-sm font-medium text-slate-300 transition hover:border-rose-500/60 hover:text-rose-300 disabled:cursor-not-allowed disabled:opacity-40"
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
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-6 py-3 font-semibold shadow-lg shadow-indigo-900/40 transition hover:from-indigo-500 hover:to-violet-500 disabled:cursor-wait disabled:opacity-70"
          >
            {isProcessing && (
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
            )}
            {isProcessing ? "Procesando..." : "Procesar con IA"}
          </button>

          {notice && (
            <p
              role="alert"
              className="rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-2 text-sm text-amber-200"
            >
              {notice}
            </p>
          )}
        </div>

        {/* 3. Lista de elementos */}
        {processStatus === "done" && (
          <section aria-labelledby="elements-title" className="mt-10">
            <div className="mb-4 flex items-baseline justify-between">
              <h2 id="elements-title" className="text-lg font-semibold">
                Elementos propuestos
              </h2>
              <span className="text-sm text-slate-400">
                {acceptedCount} de {elements.length} aceptados
              </span>
            </div>

            {elements.length === 0 ? (
              <p className="rounded-xl border border-dashed border-slate-800 p-8 text-center text-slate-500">
                No quedan elementos en la lista.
              </p>
            ) : (
              <ul className="space-y-4">
                {elements.map((el) => (
                  <li
                    key={el.id}
                    className={`rounded-xl border bg-slate-900/60 p-5 transition ${
                      el.accepted
                        ? "border-emerald-500/40 shadow-md shadow-emerald-900/20"
                        : "border-slate-800 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-xs text-slate-500">{el.id}</span>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ${TYPE_STYLES[el.tipo]}`}
                      >
                        {TYPE_LABELS[el.tipo]}
                      </span>
                      {el.accepted && (
                        <span className="text-xs font-medium text-emerald-400">Aceptado</span>
                      )}
                    </div>

                    {editingId === el.id ? (
                      <textarea
                        id={`txt-editar-${el.id}`}
                        value={draftText}
                        onChange={(e) => setDraftText(e.target.value)}
                        rows={2}
                        className="mt-3 w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-sm focus:border-indigo-500 focus:outline-none"
                      />
                    ) : (
                      <p className="mt-3 text-slate-100">{el.texto}</p>
                    )}

                    {/* Frase de origen */}
                    <blockquote className="mt-3 border-l-2 border-amber-400/60 pl-3 text-sm italic text-amber-200/80">
                      <span className="not-italic text-xs uppercase tracking-wide text-slate-500">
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
                          className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium transition hover:bg-indigo-500 disabled:opacity-40"
                        >
                          Listo
                        </button>
                      ) : (
                        <button
                          id={`btn-editar-${el.id}`}
                          type="button"
                          onClick={() => handleStartEdit(el)}
                          className="rounded-md border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-indigo-500/60 hover:text-indigo-300"
                        >
                          Editar
                        </button>
                      )}
                      <button
                        id={`btn-borrar-${el.id}`}
                        type="button"
                        onClick={() => handleDelete(el.id)}
                        className="rounded-md border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-rose-500/60 hover:text-rose-300"
                      >
                        Borrar
                      </button>
                      <button
                        id={`btn-aceptar-${el.id}`}
                        type="button"
                        onClick={() => handleToggleAccept(el.id)}
                        className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                          el.accepted
                            ? "bg-emerald-600/20 text-emerald-300 ring-1 ring-emerald-500/40 hover:bg-emerald-600/30"
                            : "border border-slate-700 text-slate-300 hover:border-emerald-500/60 hover:text-emerald-300"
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
            <div className="mt-8 flex items-center justify-end gap-4 border-t border-slate-800 pt-6">
              {saveStatus === "saved" && (
                <span className="text-sm text-emerald-400">Lista guardada.</span>
              )}
              <button
                id="btn-guardar-elementos"
                type="button"
                onClick={handleSave}
                disabled={saveStatus === "saving" || editingId !== null}
                className="rounded-xl bg-emerald-600 px-6 py-2.5 font-semibold transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-50"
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
