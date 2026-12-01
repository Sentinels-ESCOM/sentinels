import Link from "next/link";
import { FileSearch } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Empty } from "@/components/sentinels/empty";

/**
 * El vacío de «todavía no hay análisis» del tablero y del reporte (S042-P3, T05.6). Antes solo
 * decía qué hacer; ahora lleva a hacerlo con «Subir código».
 *
 * `hayCodigo`: false si ya se sabe que el proyecto no tiene archivos que se puedan analizar;
 * null si no se sabe (el reporte no lo consulta).
 */
export function SinAnalisis({
  proyectoId,
  hayCodigo = null,
}: {
  proyectoId: string;
  hayCodigo?: boolean | null;
}) {
  return (
    <Card>
      <Empty
        icono={FileSearch}
        titulo="Este proyecto todavía no se ha analizado."
        accion={
          <Button asChild variant="secundario">
            <Link href={`/proyectos/${proyectoId}`}>Subir código</Link>
          </Button>
        }
      >
        {hayCodigo === false
          ? "El proyecto todavía no tiene código que se pueda analizar. Súbelo y después presiona «Analizar código»."
          : "Sube el código en la página del proyecto y presiona «Analizar código»."}
      </Empty>
    </Card>
  );
}

/** Por qué «Analizar código» está deshabilitado; null si se puede analizar o todavía no se sabe. */
export function motivoSinAnalizar(analizables: number | null): string | null {
  return analizables === 0
    ? "Sube código para poder analizar: el proyecto no tiene archivos que se puedan analizar."
    : null;
}
