"use client";

import { LoaderCircle } from "lucide-react";
import { useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { EstadoConsultandoIa, EstadoError } from "@/components/sentinels/indicadores-estado";
import { SelectorModeloIa } from "@/components/sentinels/selector-modelo-ia";
import { ejecutarConsultaUnaVez } from "@/lib/consulta-ia-segura";
import { avisarConsultaIa, textoConsumoIa } from "@/lib/cuota-ia";
import { solicitarExplicacion } from "@/lib/explicaciones";
import { rutaHallazgo } from "@/lib/navegacion";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

type EstadoPanel =
  | { tipo: "sin-pedir" }
  | { tipo: "cargando" }
  | {
      tipo: "con-explicacion";
      texto: string;
      modelo: string;
      version: string;
    }
  | { tipo: "error"; estadoError: import("@/lib/estado-api").EstadoErrorResuelto };

export function ExplicacionHallazgo({
  proyectoId,
  hallazgo,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
}) {
  const [estado, setEstado] = useState<EstadoPanel>({ tipo: "sin-pedir" });
  const solicitudEnCurso = useRef(false);

  async function explicar() {
    await ejecutarConsultaUnaVez(solicitudEnCurso, async () => {
      setEstado({ tipo: "cargando" });
      try {
        const resultado = await solicitarExplicacion(proyectoId, hallazgo);
        avisarConsultaIa();
        if (resultado.ok) {
          setEstado({ tipo: "con-explicacion", ...resultado.explicacion });
        } else {
          setEstado({ tipo: "error", estadoError: resultado.estadoError });
        }
      } finally {
        setEstado((actual) => actual.tipo === "cargando" ? { tipo: "sin-pedir" } : actual);
      }
    });
  }

  return (
    <Card data-estado-explicacion={estado.tipo}>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>Explicación</CardTitle>
        <SelectorModeloIa />
      </CardHeader>
      <CardContent className="grid justify-items-start gap-4">
        <Button
          type="button"
          variant="primario"
          disabled={estado.tipo === "cargando"}
          aria-busy={estado.tipo === "cargando"}
          onClick={explicar}
        >
          {estado.tipo === "cargando" ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
          {estado.tipo === "cargando" ? "Consultando a la IA…" : "Explicar con IA"}
        </Button>
        <p className="text-meta text-texto-secundario">{textoConsumoIa()}</p>
        {estado.tipo === "cargando" ? <EstadoConsultandoIa /> : null}
        {estado.tipo === "con-explicacion" ? (
          <div className="grid gap-3" aria-live="polite">
            <div className="flex flex-wrap items-center gap-3">
              <BadgeIa estado="sin-validar" modelo={estado.modelo} />
              <span className="text-meta text-texto-secundario">
                Versión: {estado.version}
              </span>
            </div>
            <p className="text-cuerpo">{estado.texto}</p>
          </div>
        ) : null}
        {estado.tipo === "error" ? (
          <EstadoError
            error={estado.estadoError}
            proyectoId={proyectoId}
            volver={rutaHallazgo(proyectoId, hallazgo.id)}
            onAccion={explicar}
          />
        ) : null}
      </CardContent>
    </Card>
  );
}
