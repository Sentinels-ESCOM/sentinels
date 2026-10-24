"use client";

import { useState } from "react";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import {
  etiquetaVeredicto,
  solicitarCorreccion,
  type CorreccionPropuesta,
} from "@/lib/correccion";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

// Cambiar esta única línea a false si Luis decide posponer la ruta hasta integrar A06/A36.
const CORRECCION_DISPONIBLE = true;

type EstadoPanel =
  | { tipo: "inactivo" }
  | { tipo: "cargando" }
  | { tipo: "exito"; correccion: CorreccionPropuesta }
  | { tipo: "error"; mensaje: string }
  | { tipo: "no-disponible" };

function colorDeLinea(linea: string): string {
  if (linea.startsWith("---") || linea.startsWith("+++")) return "text-codigo-numero";
  if (linea.startsWith("-")) return "text-codigo-borrado";
  if (linea.startsWith("+")) return "text-codigo-agregado";
  return "text-codigo-texto";
}

function Propuesta({ correccion }: { correccion: CorreccionPropuesta }) {
  const estadoVeredicto = etiquetaVeredicto(correccion);

  return (
    <div className="grid gap-3" aria-live="polite">
      <div className="flex flex-wrap items-center gap-3">
        {correccion.diff === null ? (
          <span className="inline-flex h-5 items-center gap-1 rounded-sm border border-dashed border-borde-control bg-superficie-suave px-1.5 text-meta font-medium text-texto-secundario">
            <span className="font-mono">[IA]</span>
            sin corrección
          </span>
        ) : (
          <BadgeIa estado="sin-validar" modelo={correccion.modelo} />
        )}
        {correccion.diff === null ? (
          <span className="font-mono text-codigo text-texto-terciario">
            {correccion.modelo}
          </span>
        ) : null}
        <span className="text-meta text-texto-secundario">
          Versión: {correccion.version}
        </span>
        <span className="text-meta text-texto-secundario">
          Estado: {correccion.estado === "sin corrección" ? "sin corrección" : estadoVeredicto}
        </span>
      </div>
      <p className="text-cuerpo">{correccion.veredicto.resumen}</p>
      {correccion.veredicto.criterios.length > 0 ? (
        <ul className="grid gap-2 text-meta">
          {correccion.veredicto.criterios.map((criterio) => (
            <li key={criterio.nombre} className="grid gap-1">
              <span className={criterio.cumple ? "text-exito" : "text-critica"}>
                {criterio.nombre}: {criterio.cumple ? "Cumple" : "No cumple"}
              </span>
              <span className="text-texto-secundario">{criterio.detalle}</span>
            </li>
          ))}
        </ul>
      ) : null}
      {correccion.diff === null ? (
        <Alert estado="aviso">
          <AlertDescription>No se pudo proponer una corrección aplicable.</AlertDescription>
        </Alert>
      ) : (
        <pre
          aria-label="Diff de la corrección propuesta; no se aplica al proyecto"
          className="max-w-full overflow-x-auto rounded-md bg-codigo-fondo p-3 font-mono text-codigo ring-1 ring-codigo-borde"
        >
          <code>
            {correccion.diff.split("\n").map((linea, indice) => (
              <span className={`block whitespace-pre ${colorDeLinea(linea)}`} key={indice}>
                {linea || " "}
              </span>
            ))}
          </code>
        </pre>
      )}
      <p className="text-meta text-texto-secundario">
        La propuesta solo se muestra; no se aplica al proyecto.
      </p>
    </div>
  );
}

export function PropuestaCorreccion({
  proyectoId,
  hallazgo,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
}) {
  const [estado, setEstado] = useState<EstadoPanel>({ tipo: "inactivo" });

  async function proponer() {
    if (!CORRECCION_DISPONIBLE) {
      setEstado({ tipo: "no-disponible" });
      return;
    }

    setEstado({ tipo: "cargando" });
    const resultado = await solicitarCorreccion(proyectoId, hallazgo);
    if (resultado.ok) {
      setEstado({ tipo: "exito", correccion: resultado.correccion });
    } else if (resultado.status === 404) {
      setEstado({ tipo: "no-disponible" });
    } else {
      setEstado({ tipo: "error", mensaje: resultado.detail });
    }
  }

  return (
    <section className="grid gap-3 border-t border-borde pt-4" aria-labelledby="titulo-correccion">
      <h3 id="titulo-correccion" className="text-h3 font-semibold text-marca">
        Propuesta de corrección
      </h3>
      <Button
        type="button"
        variant="secundario"
        onClick={proponer}
        disabled={estado.tipo === "cargando"}
        aria-busy={estado.tipo === "cargando"}
      >
        {estado.tipo === "cargando" ? "Proponiendo corrección…" : "Proponer corrección"}
      </Button>
      {estado.tipo === "cargando" ? (
        <p className="text-cuerpo text-texto-secundario" role="status" aria-live="polite">
          Solicitando una propuesta de corrección…
        </p>
      ) : null}
      {estado.tipo === "error" ? (
        <Alert estado="error" aria-live="assertive">
          <AlertDescription>{estado.mensaje}</AlertDescription>
        </Alert>
      ) : null}
      {estado.tipo === "no-disponible" ? (
        <Alert estado="info" aria-live="polite">
          <AlertDescription>
            La propuesta de corrección aún no está disponible
          </AlertDescription>
        </Alert>
      ) : null}
      {estado.tipo === "exito" ? <Propuesta correccion={estado.correccion} /> : null}
    </section>
  );
}
