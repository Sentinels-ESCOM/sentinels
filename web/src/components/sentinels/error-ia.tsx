import Link from "next/link";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { enlaceParaResolver, TEXTO_ACEPTACION_POR_PROYECTO } from "@/lib/explicaciones";

/**
 * Error de una consulta de IA (SP7-A20). Sin aceptación (403, RN-09) dice que es por proyecto y
 * lleva a aceptarla; al aceptar se regresa a `volver`. Nunca acepta sola: lo decide la persona.
 * Cualquier otro error muestra el mensaje de la API tal cual.
 */
export function ErrorIa({
  status,
  mensaje,
  proyectoId,
  volver,
}: {
  status: number | null;
  mensaje: string;
  proyectoId: string;
  volver: string;
}) {
  const enlace = enlaceParaResolver(status, proyectoId, volver);

  if (!enlace) {
    return (
      <Alert estado="error" aria-live="assertive">
        <AlertDescription>{mensaje}</AlertDescription>
      </Alert>
    );
  }

  return (
    <Alert estado="aviso" aria-live="polite" data-estado-ia="sin-aceptacion">
      <AlertDescription className="gap-2">
        <p>{mensaje}</p>
        <p>{TEXTO_ACEPTACION_POR_PROYECTO}</p>
        <Button asChild variant="secundario" size="sm">
          <Link href={enlace.href}>{enlace.texto}</Link>
        </Button>
      </AlertDescription>
    </Alert>
  );
}
