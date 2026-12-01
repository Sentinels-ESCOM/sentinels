"use client";

import { useCallback, useEffect, useState } from "react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ContenidoInicio } from "@/components/sentinels/inicio-contenido";
import { EstadoServidorDespertando } from "@/components/sentinels/indicadores-estado";
import { apiJson, ErrorApi } from "@/lib/api";
import { consultarCuotaIa, type EstadoCuota } from "@/lib/cuota-ia";
import { consultarEstadoServicio, type EstadoServicio } from "@/lib/estado-servicio";
import { esDatosInicio, type DatosInicio } from "@/lib/inicio";
import { esperarServidor } from "@/lib/servidor-dormido";

// /inicio (SP8-A31): una petición a GET /inicio con el token (la API junta todo con la RLS), la
// cuota del mismo origen que cuota-sesion (GET /cuota) y el estado del servicio (GET /health).
type Carga =
  | { tipo: "cargando"; despertando: boolean }
  | { tipo: "listo"; datos: DatosInicio }
  | { tipo: "error"; mensaje: string };

export default function PaginaInicio() {
  const [carga, setCarga] = useState<Carga>({ tipo: "cargando", despertando: false });
  const [cuota, setCuota] = useState<EstadoCuota | null>(null);
  const [servicio, setServicio] = useState<EstadoServicio | null | "cargando">("cargando");

  const cargar = useCallback(async () => {
    setCarga({ tipo: "cargando", despertando: false });
    try {
      const datos = await esperarServidor((signal) => apiJson("/inicio", { signal }), {
        alTardar: () => setCarga({ tipo: "cargando", despertando: true }),
      });
      if (!esDatosInicio(datos)) {
        setCarga({ tipo: "error", mensaje: "La API respondió algo que no se pudo leer." });
        return;
      }
      setCarga({ tipo: "listo", datos });
    } catch (error) {
      setCarga({
        tipo: "error",
        mensaje: error instanceof ErrorApi ? error.message : "No se pudo cargar el inicio.",
      });
    }
  }, []);

  useEffect(() => {
    void cargar();
    void consultarCuotaIa().then(setCuota);
    void consultarEstadoServicio().then(setServicio);
  }, [cargar]);

  if (carga.tipo === "listo") {
    return <ContenidoInicio datos={carga.datos} cuota={cuota} servicio={servicio} />;
  }

  return (
    <main className="mx-auto flex w-full max-w-[1240px] flex-col gap-6 px-4 py-4 sm:px-6 sm:py-8">
      <h1 className="text-h1 font-semibold text-marca">Inicio</h1>
      {carga.tipo === "error" ? (
        <Alert estado="error">
          <AlertDescription>
            {carga.mensaje}{" "}
            <Button variant="secundario" size="sm" onClick={() => void cargar()}>
              Reintentar
            </Button>
          </AlertDescription>
        </Alert>
      ) : (
        <div role="status" aria-live="polite" className="flex flex-col gap-4">
          {carga.despertando ? <EstadoServidorDespertando /> : <span className="sr-only">Cargando el inicio…</span>}
          <Skeleton className="h-10 w-full" />
          <Skeleton className="h-64 w-full" />
        </div>
      )}
    </main>
  );
}
