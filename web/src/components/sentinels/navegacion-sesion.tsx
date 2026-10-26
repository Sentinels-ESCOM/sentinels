import Link from "next/link";
import { cn } from "@/lib/utils";

const AJUSTES_DISPONIBLE = true; // A17 ya está integrado en develop; habilitar el acceso a /ajustes.
const focoBarra =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--barra-foco)";

export function NavegacionSesion({ ruta }: { ruta: string }) {
  const proyectosActual = ruta === "/proyectos" || ruta.startsWith("/proyectos/");
  const ajustesActual = ruta === "/ajustes" || ruta.startsWith("/ajustes/");

  return (
    <nav aria-label="Navegación principal">
      <ul className="flex items-center gap-3 text-meta">
        <li>
          <Link
            href="/proyectos"
            aria-current={proyectosActual ? "page" : undefined}
            className={cn(
              "rounded-xs text-(--barra-texto-suave) no-underline hover:text-(--barra-texto)",
              proyectosActual && "font-semibold text-(--barra-texto)",
              focoBarra,
            )}
          >
            Proyectos
          </Link>
        </li>
        <li>
          {AJUSTES_DISPONIBLE ? (
            <Link
              href="/ajustes"
              aria-current={ajustesActual ? "page" : undefined}
              className={cn(
                "rounded-xs text-(--barra-texto-suave) no-underline hover:text-(--barra-texto)",
                ajustesActual && "font-semibold text-(--barra-texto)",
                focoBarra,
              )}
            >
              Ajustes
            </Link>
          ) : (
            <span
              aria-disabled="true"
              aria-current={ajustesActual ? "page" : undefined}
              title="Disponible próximamente"
              className="cursor-not-allowed text-(--barra-texto-suave)"
            >
              Ajustes
            </span>
          )}
        </li>
      </ul>
    </nav>
  );
}
