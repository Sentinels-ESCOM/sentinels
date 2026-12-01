import Link from "next/link";
import { Barra } from "@/components/sentinels/barra";

// Barra sin sesión (design/pantallas/sp08 §7): logo a «/», «Iniciar sesión» y «Crear cuenta».
export function BarraPublica() {
  return (
    <Barra
      acciones={
        <div className="flex items-center gap-3">
          <Link
            href="/entrar"
            className="rounded-md px-3 py-1.5 text-(--barra-texto) no-underline hover:bg-(--barra-texto)/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--barra-foco)"
          >
            Iniciar sesión
          </Link>
          <Link
            href="/registro"
            className="rounded-md border border-(--boton-primario-borde) bg-(--boton-primario-fondo) px-4 py-2 font-semibold text-(--boton-primario-texto) no-underline hover:bg-(--boton-primario-fondo-hover) focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--barra-foco)"
          >
            Crear cuenta
          </Link>
        </div>
      }
    />
  );
}
