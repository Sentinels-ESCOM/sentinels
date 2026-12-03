"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { ListChecks } from "lucide-react";
import { apiJson } from "@/lib/api";
import {
  etiquetaTipo,
  fechaCorta,
  leerReglas,
  resumenConteo,
  type EstadoReglas,
} from "@/lib/reglas-negocio";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Empty } from "@/components/sentinels/empty";
import { EstadoServidorDespertando } from "@/components/sentinels/indicadores-estado";
import { ProbarReglaAhora } from "@/components/sentinels/probar-regla-ahora";
import { rutaEditorDeContexto } from "@/lib/ruta-contexto";
import { ProyectoNoDisponible } from "@/components/sentinels/proyecto-no-disponible";

interface ProyectoData {
  id: string;
  nombre?: string;
}

export default function ReglasNegocioPage() {
  const params = useParams();
  const idRaw = params?.id;
  const proyectoId = Array.isArray(idRaw) ? idRaw[0] : (idRaw as string) || "";

  const [nombreProyecto, setNombreProyecto] = useState<string>("");
  // Reglas guardadas del contexto (SP6-A21, GET /proyectos/{id}/contexto/elementos)
  const [reglas, setReglas] = useState<EstadoReglas>({ tipo: "cargando" });
  const [despertando, setDespertando] = useState(false);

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

  const cargarReglas = useCallback(async () => {
    if (!proyectoId) return;
    setReglas({ tipo: "cargando" });
    setDespertando(false);
    // S042-P3 (l): si la API tarda más de 5 s, se avisa que el servidor está despertando
    setReglas(await leerReglas(proyectoId, { alTardar: () => setDespertando(true) }));
    setDespertando(false);
  }, [proyectoId]);

  useEffect(() => {
    cargarReglas();
  }, [cargarReglas]);

  const etiquetaRetorno = nombreProyecto ? `← ${nombreProyecto}` : "← Volver al proyecto";
  const rutaContexto = `/proyectos/${encodeURIComponent(proyectoId)}/contexto?volver=${encodeURIComponent(
    `/proyectos/${proyectoId}/reglas`,
  )}`;

  // Proyecto de otra cuenta o inexistente: solo el aviso, sin reglas ni «Probar una regla» (RN-05)
  if (reglas.tipo === "ajeno") {
    return (
      <main className="min-h-screen bg-fondo text-texto font-sans">
        <div className="mx-auto max-w-[1280px] px-6 py-6 pb-12">
          <div className="mx-auto max-w-[960px]">
            <ProyectoNoDisponible />
          </div>
        </div>
      </main>
    );
  }

  const elementos = reglas.tipo === "listo" ? reglas.datos.elementos : [];
  const fechaGuardado = reglas.tipo === "listo" ? fechaCorta(reglas.datos.actualizado_en) : null;
  const subtitulo =
    elementos.length > 0
      ? `Salieron del contexto que guardaste${fechaGuardado ? ` el ${fechaGuardado}` : ""} · ${resumenConteo(
          elementos,
        )} · la IA las usa al explicar y al resumir`
      : "Salen del contexto que guardas · la IA las usa al explicar y al resumir";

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
              <p className="m-0 mt-0.5 text-xs leading-4 text-texto-terciario">{subtitulo}</p>
            </div>
            <div>
              <Button asChild variant="secundario" size="md">
                <Link href={rutaEditorDeContexto(proyectoId)}>Editar contexto</Link>
              </Button>
            </div>
          </div>

          {/* Reglas del contexto con su texto completo y su frase de origen (SP6-A21, RF-32) */}
          {reglas.tipo === "cargando" && despertando ? <EstadoServidorDespertando /> : null}
          {reglas.tipo === "cargando" && (
            <section
              aria-label="Cargando las reglas del contexto"
              aria-busy="true"
              className="overflow-hidden rounded-xl border border-borde bg-superficie"
            >
              {[1, 2, 3].map((i) => (
                <div key={i} className="grid grid-cols-[56px_minmax(0,1fr)] gap-4 border-b border-borde px-4 py-3.5 last:border-b-0">
                  <Skeleton className="h-4 w-8" />
                  <div className="space-y-2">
                    <Skeleton className="h-4 w-3/4" />
                    <Skeleton className="h-3 w-1/2" />
                  </div>
                </div>
              ))}
            </section>
          )}

          {reglas.tipo === "error" && (
            <Alert estado="error">
              <AlertDescription className="flex w-full flex-wrap items-center justify-between gap-4">
                <span>No se pudieron leer las reglas: {reglas.mensaje}</span>
                <Button variant="secundario" size="sm" onClick={cargarReglas}>
                  Reintentar
                </Button>
              </AlertDescription>
            </Alert>
          )}

          {reglas.tipo === "listo" && elementos.length === 0 && (
            <section
              aria-label="Reglas del contexto"
              className="rounded-xl border border-borde bg-superficie"
            >
              <Empty
                icono={ListChecks}
                titulo="Todavía no hay reglas guardadas"
                accion={
                  <Button asChild variant="primario">
                    <Link href={rutaContexto}>Procesar contexto</Link>
                  </Button>
                }
              >
                Procesa tu contexto con IA, revisa lo que propone y guárdalo: cada regla aparecerá aquí
                con la frase de tu contexto de la que salió.
              </Empty>
            </section>
          )}

          {elementos.length > 0 && (
            <section
              aria-label="Reglas del contexto"
              className="overflow-hidden rounded-xl border border-borde bg-superficie"
            >
              {elementos.map((regla) => (
                <article
                  key={regla.id}
                  className="grid grid-cols-[56px_minmax(0,1fr)] gap-x-4 gap-y-1 border-b border-borde px-4 py-3.5 last:border-b-0"
                >
                  <span className="pt-px font-mono text-codigo text-texto-terciario">{regla.id}</span>
                  <div className="flex min-w-0 flex-col gap-1.5">
                    <div className="flex flex-wrap items-start gap-2">
                      <p className="m-0 min-w-0 flex-[1_1_420px] font-medium text-texto">{regla.texto}</p>
                      <Badge variant="neutro" className="bg-superficie-suave text-texto-secundario">
                        {etiquetaTipo(regla.tipo)}
                      </Badge>
                    </div>
                    <p className="m-0 text-xs leading-4 text-texto-terciario">
                      De tu contexto: <q className="italic text-texto-secundario">{regla.frase_origen}</q>
                    </p>
                  </div>
                </article>
              ))}
            </section>
          )}

          {/* Sección de Probar una regla ahora (SP6-A18 · Jessica) */}
          <ProbarReglaAhora proyectoId={proyectoId} />
        </div>
      </div>
    </main>
  );
}
