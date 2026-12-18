"use client";

import { useState } from "react";
import { Trash2 } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { apiFetch } from "@/lib/api";

type BotonBorrarProyectoProps = {
  projectId: string;
  projectName: string;
  onDeleted: (projectId: string) => void;
};

function getDeleteErrorMessage(status: number): string {
  if (status === 401) {
    return "Tu sesión venció. Inicia sesión de nuevo e inténtalo.";
  }
  if (status === 404) {
    return "No se encontró el proyecto o no tienes permiso para borrarlo.";
  }
  if (status === 503) {
    return "La API no está disponible en este momento. Inténtalo más tarde.";
  }
  return "No se pudo borrar el proyecto. Inténtalo de nuevo.";
}

export function BotonBorrarProyecto({
  projectId,
  projectName,
  onDeleted,
}: BotonBorrarProyectoProps) {
  const [isConfirming, setIsConfirming] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState("");

  async function handleDelete() {
    if (isDeleting) return;

    setError("");
    setIsDeleting(true);

    try {
      const response = await apiFetch(`/proyectos/${projectId}`, {
        method: "DELETE",
      });

      if (!response.ok) {
        setError(getDeleteErrorMessage(response.status));
        return;
      }

      onDeleted(projectId);
      setIsConfirming(false);
    } catch {
      setError(
        "No se pudo conectar con la API. Revisa tu conexión e inténtalo de nuevo.",
      );
    } finally {
      setIsDeleting(false);
    }
  }

  return (
    <AlertDialog
      open={isConfirming}
      onOpenChange={(open) => {
        if (!isDeleting) {
          setError("");
          setIsConfirming(open);
        }
      }}
    >
      <AlertDialogTrigger asChild>
        {/* S043-P2: acción secundaria (fantasma); lo destructivo queda en el diálogo de confirmación. */}
        <Button
          type="button"
          variant="fantasma"
          size="sm"
          className="text-error hover:text-error"
          aria-label={`Borrar proyecto «${projectName}»`}
          onClick={() => setError("")}
        >
          <Trash2 aria-hidden />
          Borrar
        </Button>
      </AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>¿Borrar «{projectName}»?</AlertDialogTitle>
          <AlertDialogDescription>
            Esta acción elimina el proyecto y no se puede deshacer.
          </AlertDialogDescription>
        </AlertDialogHeader>

        {error && (
          <Alert estado="error">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        <AlertDialogFooter className="mt-2">
          <AlertDialogCancel disabled={isDeleting}>
            Cancelar
          </AlertDialogCancel>
          <AlertDialogAction
            variant="destructivo"
            disabled={isDeleting}
            aria-busy={isDeleting}
            onClick={(event) => {
              event.preventDefault();
              void handleDelete();
            }}
          >
            {isDeleting ? "Borrando…" : "Sí, borrar proyecto"}
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}
