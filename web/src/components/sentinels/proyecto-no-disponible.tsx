import Link from "next/link";
import { FolderX } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Empty } from "@/components/sentinels/empty";
import { MENSAJE_PROYECTO_AJENO } from "@/lib/acceso-proyecto";

// SP5-A17.2 (cierra H6): lo único que se ve al abrir un proyecto inexistente o de otra cuenta.
// Sin pestañas de carga, sin «Analizar» y sin el id de la URL.
export function ProyectoNoDisponible() {
  return (
    <Card>
      <Empty
        icono={FolderX}
        titulo={MENSAJE_PROYECTO_AJENO}
        accion={
          <Link
            href="/proyectos"
            className="text-cuerpo font-semibold text-marca no-underline hover:text-marca-hover"
          >
            ← Volver a mis proyectos
          </Link>
        }
      >
        Revisa la dirección o elige uno de tus proyectos.
      </Empty>
    </Card>
  );
}
