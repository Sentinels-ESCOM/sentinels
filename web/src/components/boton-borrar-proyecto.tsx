"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";

type BotonBorrarProyectoProps = {
  projectId: string;
  onDeleted: (projectId: string) => void;
};

export function BotonBorrarProyecto({
  projectId,
  onDeleted,
}: BotonBorrarProyectoProps) {
  const [isConfirming, setIsConfirming] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState("");

  async function handleDelete() {
    setError("");
    setIsDeleting(true);

    try {
      const response = await apiFetch(`/proyectos/${projectId}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        setError("No se pudo borrar el proyecto.");
        return;
      }
    } catch {
      setError("No se pudo borrar el proyecto.");
      return;
    } finally {
      setIsDeleting(false);
    }

    onDeleted(projectId);
    setIsConfirming(false);
  }

  function cancelDelete() {
    setError("");
    setIsConfirming(false);
  }

  return (
    <>
      <button
        className="rounded-lg border border-critica px-3 py-2 font-medium text-critica focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:bg-superficie-suave"
        onClick={() => {
          setError("");
          setIsConfirming(true);
        }}
        type="button"
      >
        Borrar proyecto
      </button>

      {isConfirming && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-marca/50 p-4">
          <section
            aria-describedby="confirmar-borrado-descripcion"
            aria-labelledby="confirmar-borrado-titulo"
            aria-modal="true"
            className="w-full max-w-md rounded-2xl border border-borde bg-superficie p-6 text-texto shadow-xl"
            role="alertdialog"
          >
            <h2
              className="text-xl font-semibold"
              id="confirmar-borrado-titulo"
            >
              Confirmar borrado
            </h2>
            <p
              className="mt-3 text-sm text-texto-suave"
              id="confirmar-borrado-descripcion"
            >
              ¿Borrar este proyecto? Esta acción no se puede deshacer.
            </p>

            {error && (
              <p
                className="mt-4 rounded-lg border border-critica bg-superficie-suave px-3 py-2 text-sm text-critica"
                role="alert"
              >
                {error}
              </p>
            )}

            <div className="mt-6 flex justify-end gap-3">
              <button
                className="rounded-lg border border-borde bg-superficie px-4 py-2 font-medium text-texto focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:bg-superficie-suave disabled:cursor-not-allowed disabled:opacity-60"
                disabled={isDeleting}
                onClick={cancelDelete}
                type="button"
              >
                Cancelar
              </button>
              <button
                className="rounded-lg bg-critica px-4 py-2 font-semibold text-superficie focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-60"
                disabled={isDeleting}
                onClick={handleDelete}
                type="button"
              >
                {isDeleting ? "Borrando…" : "Borrar"}
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  );
}
