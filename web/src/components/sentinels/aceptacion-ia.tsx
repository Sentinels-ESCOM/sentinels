import { Loader2 } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";

// S042-P3 (j): la aceptación de IA con sus estados a la vista. Antes, si la consulta inicial
// fallaba solo quedaba un `console.error` y la pantalla decía «Sin aceptación» como si fuera
// cierto; y «Aceptar» / «Revocar» no decían que estaban trabajando.

export type CargaAceptacion = "cargando" | "lista" | "error";
export type AccionAceptacion = "aceptando" | "revocando" | null;

export const MENSAJE_ERROR_ACEPTACION =
  "No se pudo consultar si este proyecto tiene la aceptación de IA. Inténtalo de nuevo.";

/** Lo que se ve mientras se consulta la aceptación o si la consulta falló; nada cuando ya se leyó. */
export function EstadoAceptacionIa({
  carga,
  onReintentar,
}: {
  carga: CargaAceptacion;
  onReintentar: () => void;
}) {
  if (carga === "cargando") {
    return (
      <p role="status" aria-live="polite" className="flex items-center gap-2 text-meta text-texto-secundario">
        <Loader2 aria-hidden className="size-4 motion-safe:animate-spin" />
        Consultando la aceptación de IA…
      </p>
    );
  }
  if (carga === "error") {
    return (
      <Alert estado="error" role="alert">
        <AlertDescription className="gap-2">
          <p>{MENSAJE_ERROR_ACEPTACION}</p>
          <Button type="button" variant="secundario" size="sm" onClick={onReintentar}>
            Reintentar
          </Button>
        </AlertDescription>
      </Alert>
    );
  }
  return null;
}

/** «Aceptar» y «Revocar». Solo se pueden usar con la aceptación ya leída y sin otra acción en curso. */
export function BotonesAceptacionIa({
  vigente,
  carga,
  enCurso,
  onAceptar,
  onRevocar,
}: {
  vigente: boolean;
  carga: CargaAceptacion;
  enCurso: AccionAceptacion;
  onAceptar: () => void;
  onRevocar: () => void;
}) {
  const bloqueado = carga !== "lista" || enCurso !== null;
  return (
    <>
      <Button
        id="btn-aceptar-ia"
        type="button"
        variant="primario"
        onClick={onAceptar}
        disabled={bloqueado || vigente}
        aria-busy={enCurso === "aceptando"}
      >
        {enCurso === "aceptando" ? <Loader2 aria-hidden className="size-4 motion-safe:animate-spin" /> : null}
        {enCurso === "aceptando" ? "Aceptando…" : "Aceptar"}
      </Button>
      <Button
        id="btn-revocar-ia"
        type="button"
        variant="secundario"
        onClick={onRevocar}
        disabled={bloqueado || !vigente}
        aria-busy={enCurso === "revocando"}
      >
        {enCurso === "revocando" ? <Loader2 aria-hidden className="size-4 motion-safe:animate-spin" /> : null}
        {enCurso === "revocando" ? "Revocando…" : "Revocar"}
      </Button>
    </>
  );
}
