"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { apiJson } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { ProbarReglaAhora } from "@/components/sentinels/probar-regla-ahora";

interface ProyectoData {
  id: string;
  nombre?: string;
}

export default function ReglasNegocioPage() {
  const params = useParams();
  const idRaw = params?.id;
  const proyectoId = Array.isArray(idRaw) ? idRaw[0] : (idRaw as string) || "";

  const [nombreProyecto, setNombreProyecto] = useState<string>("");

  useEffect(() => {
    if (!proyectoId) return;
    let activo = true;
    apiJson(`/proyectos/${encodeURIComponent(proyectoId)}`)
      .then((data) => {
        if (!activo) return;
        const p = data as ProyectoData;
        if (p?.nombre) setNombreProyecto(p.nombre);
      })
      .catch(() => {
        // Si no se puede obtener el nombre, se muestra el ID de respaldo
      });
    return () => {
      activo = false;
    };
  }, [proyectoId]);

  const etiquetaRetorno = nombreProyecto ? `← ${nombreProyecto}` : "← Volver al proyecto";

  return (
    <main className="min-h-screen bg-fondo text-texto font-sans">
      <div className="mx-auto max-w-[1280px] px-6 py-6 pb-12">
        <div className="mx-auto flex max-w-[960px] flex-col gap-4">
          {/* Encabezado de la pantalla (Reglas-negocio.dc.html) */}
          <div className="flex flex-wrap items-end gap-4">
            <div className="min-w-0 flex-1">
              <Link
                href={`/proyectos/${encodeURIComponent(proyectoId)}`}
                className="text-xs text-marca no-underline hover:text-marca-hover"
              >
                {etiquetaRetorno}
              </Link>
              <h1 className="m-0 mt-1 text-2xl font-semibold leading-8 tracking-tight text-marca">
                Reglas de negocio
              </h1>
              <p className="m-0 mt-0.5 text-xs leading-4 text-texto-terciario">
                Salieron del contexto que guardaste · la IA las usa al explicar y al resumir
              </p>
            </div>
            <div>
              <Button asChild variant="secundario" size="md">
                <Link
                  href={`/proyectos/${encodeURIComponent(
                    proyectoId
                  )}/contexto?volver=${encodeURIComponent(
                    `/proyectos/${proyectoId}/reglas`
                  )}`}
                >
                  Editar contexto
                </Link>
              </Button>
            </div>
          </div>

          {/* Sección de Probar una regla ahora (SP6-A18 · Jessica) */}
          <ProbarReglaAhora proyectoId={proyectoId} />
        </div>
      </div>
    </main>
  );
}
