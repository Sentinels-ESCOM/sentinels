import { CircleAlert } from "lucide-react";
import Link from "next/link";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";

export function PantallaError({
  reset,
  navegacionCompleta = false,
}: {
  reset: () => void;
  navegacionCompleta?: boolean;
}) {
  return (
    <main className="flex min-h-dvh items-center justify-center bg-fondo px-4 py-12 font-sans text-texto">
      <div className="w-full max-w-[560px] space-y-4">
        <Alert estado="error" role="alert" className="gap-y-2">
          <CircleAlert aria-hidden="true" />
          <h1 id="titulo-error" className="col-start-2 text-h1 font-semibold text-marca">
            No se pudo cargar esta página
          </h1>
          <AlertDescription>
            <p>Ocurrió un error inesperado. Inténtalo de nuevo o vuelve a tus proyectos.</p>
          </AlertDescription>
        </Alert>
        <div className="flex flex-wrap gap-2">
          <Button type="button" variant="primario" onClick={reset}>
            Reintentar
          </Button>
          <Button asChild variant="secundario">
            {navegacionCompleta ? (
              // La navegación completa reinicia la aplicación desde el límite global.
              // eslint-disable-next-line @next/next/no-html-link-for-pages
              <a href="/proyectos">Volver a proyectos</a>
            ) : (
              <Link href="/proyectos">Volver a proyectos</Link>
            )}
          </Button>
        </div>
      </div>
    </main>
  );
}
