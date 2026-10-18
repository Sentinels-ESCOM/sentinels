"use client";

import { useState } from "react";
import {
  Alert,
  AlertDescription,
} from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { solicitarExplicacion } from "@/lib/explicaciones";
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
  | { tipo: "error"; mensaje: string };

export function ExplicacionHallazgo({
  proyectoId,
  hallazgo,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
}) {
  const [estado, setEstado] = useState<EstadoPanel>({ tipo: "sin-pedir" });

  async function explicar() {
    setEstado({ tipo: "cargando" });
    const resultado = await solicitarExplicacion(proyectoId, hallazgo);
    if (resultado.ok) {
      setEstado({ tipo: "con-explicacion", ...resultado.explicacion });
    } else {
      setEstado({ tipo: "error", mensaje: resultado.detail });
    }
  }

  return (
    <Card data-estado-explicacion={estado.tipo}>
      <CardHeader>
        <CardTitle>Explicación</CardTitle>
      </CardHeader>
      <CardContent className="grid justify-items-start gap-4">
        <Button
          type="button"
          variant="primario"
          disabled={estado.tipo === "cargando"}
          aria-busy={estado.tipo === "cargando"}
          onClick={explicar}
        >
          {estado.tipo === "cargando" ? "Generando explicación…" : "Explicar con IA"}
        </Button>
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
          <Alert estado="error">
            <AlertDescription>{estado.mensaje}</AlertDescription>
          </Alert>
        ) : null}
      </CardContent>
    </Card>
  );
}
