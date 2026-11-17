"use client";

import { LoaderCircle } from "lucide-react";
import { useRef, useState } from "react";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { BloqueCodigo } from "@/components/sentinels/bloque-codigo";
import { EstadoConsultandoIa, EstadoError } from "@/components/sentinels/indicadores-estado";
import { PorQueFunciona } from "@/components/sentinels/por-que-funciona";
import { SelectorModeloIa } from "@/components/sentinels/selector-modelo-ia";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogClose,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  solicitarAlternativas,
  type Alternativa,
  type RespuestaAlternativas,
  type ResultadoAlternativas,
} from "@/lib/alternativas";
import { resumenTiempos } from "@/lib/tiempos";
import { avisarConsultaIa, textoConsumoIa } from "@/lib/cuota-ia";
import { ejecutarConsultaUnaVez } from "@/lib/consulta-ia-segura";
import { enlaceParaResolver, TEXTO_ACEPTACION_POR_PROYECTO } from "@/lib/explicaciones";
import { rutaHallazgo } from "@/lib/navegacion";
import { razonSinRecomendada } from "@/lib/sin-recomendada";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

export type EstadoPanel =
  | { tipo: "inactivo" }
  | { tipo: "cargando" }
  | { tipo: "exito"; respuesta: RespuestaAlternativas }
  | { tipo: "error"; error: Extract<ResultadoAlternativas, { ok: false }> };

function lineasDiff(diff: string) {
  return diff.split("\n").map((linea) => {
    const esBorrada = linea.startsWith("-") && !linea.startsWith("---");
    const esAgregada = linea.startsWith("+") && !linea.startsWith("+++");
    return {
      tipo: esBorrada ? "-" : esAgregada ? "+" : " ",
      texto: esBorrada || esAgregada || linea.startsWith(" ") ? linea.slice(1) : linea,
    };
  }) as Array<{ tipo: "-" | "+" | " "; texto: string }>;
}

function nombreAlternativa(alternativa: Alternativa, indice: number) {
  return alternativa.id.trim() || `Alternativa ${indice + 1}`;
}

function resumenRevision(alternativa: Alternativa) {
  if (alternativa.veredicto.resumen) return alternativa.veredicto.resumen;
  const criterios = alternativa.veredicto.criterios;
  const cumplidos = criterios?.filter((criterio) => criterio.cumple).length ??
    (alternativa.veredicto.cumple ? 3 : 0);
  return `Cumple ${cumplidos} de 3`;
}

function resumenValidacion(alternativa: Alternativa) {
  const { validacion } = alternativa;
  if (validacion.estado === "conserva") {
    return `Conserva · ${validacion.pasan_corregido} de ${validacion.total} pasan`;
  }
  if (validacion.estado === "rompe") return `Rompe ${validacion.rotas.length} pruebas`;
  return "No se pudo validar";
}

/** SP8-A15: «75 % menos» (`exito`), «18 % más lenta» (`aviso`) o «No medido» (neutro), sin cifras en este último. */
function CeldaTiempo({ alternativa }: { alternativa: Alternativa }) {
  if (!alternativa.tiempos) return null;
  const resumen = resumenTiempos(alternativa.tiempos);
  const color = resumen.tipo === "mejora" ? "text-exito" : resumen.tipo === "mas-lenta" ? "text-aviso" : "text-texto-secundario";
  return <span className={`whitespace-nowrap ${color}`}>{resumen.columna}</span>;
}

function ExplicacionIa({
  alternativa,
  respuesta,
}: {
  alternativa: Alternativa;
  respuesta: RespuestaAlternativas;
}) {
  return (
    <section className="grid gap-3 border border-dashed border-aviso bg-superficie p-4" aria-label="Explicación de la IA">
      <div className="flex flex-wrap items-center gap-3">
        <BadgeIa estado="sin-validar" modelo={respuesta.modelo} />
        <span className="text-meta text-texto-secundario">Versión: {respuesta.version}</span>
      </div>
      <h3 className="text-h3 font-semibold text-texto">
        {respuesta.alternativas.length === 1 ? "Por qué hay una sola" : "Por qué la propone el modelo"}
      </h3>
      {respuesta.alternativas.length === 1 ? (
        respuesta.razon_una_sola ? <p className="text-cuerpo text-texto-secundario">{respuesta.razon_una_sola}</p> : null
      ) : (
        <dl className="grid gap-3 text-cuerpo">
          <div>
            <dt className="font-semibold text-texto">Qué cambia</dt>
            <dd className="text-texto-secundario">{alternativa.explicacion.que_cambia}</dd>
          </div>
          <div>
            <dt className="font-semibold text-texto">Por qué resuelve</dt>
            <dd className="text-texto-secundario">{alternativa.explicacion.por_que_resuelve}</dd>
          </div>
          <div>
            <dt className="font-semibold text-texto">Qué conserva</dt>
            <dd className="text-texto-secundario">{alternativa.explicacion.que_conserva}</dd>
          </div>
        </dl>
      )}
    </section>
  );
}

function ErrorAlternativas({
  error,
  proyectoId,
  hallazgo,
  reintentar,
}: {
  error: Extract<ResultadoAlternativas, { ok: false }>;
  proyectoId: string;
  hallazgo: Hallazgo;
  reintentar: () => void;
}) {
  return (
    <EstadoError
      error={error.estadoError}
      proyectoId={proyectoId}
      volver={`/proyectos/${encodeURIComponent(proyectoId)}/analisis#hallazgo-${encodeURIComponent(hallazgo.id)}`}
      onAccion={reintentar}
    />
  );
}

function Comparacion({
  respuesta,
  activa,
  seleccionar,
}: {
  respuesta: RespuestaAlternativas;
  activa: string;
  seleccionar: (id: string) => void;
}) {
  if (respuesta.alternativas.length === 1) return null;
  // SP8-A15: la columna «Tiempo» solo en alternativas de optimización (las que traen `tiempos`).
  const conTiempos = respuesta.alternativas.some((alternativa) => alternativa.tiempos);

  return (
    <div className="grid gap-3">
      <div className="hidden overflow-x-auto rounded-md border border-borde sm:block">
        <table className="w-full min-w-[720px] table-fixed text-left text-cuerpo">
          <caption className="sr-only">Comparación de alternativas de corrección</caption>
          <thead className="bg-superficie-suave text-meta text-texto-secundario">
            {conTiempos ? (
              <tr>
                <th className="w-[20%] px-3 py-2 font-medium">Alternativa</th>
                <th className="w-[17%] px-3 py-2 font-medium">Revisión sin ejecutar</th>
                <th className="w-[24%] px-3 py-2 font-medium">Pruebas ejecutadas</th>
                <th className="w-[16%] px-3 py-2 font-medium">Tiempo</th>
                <th className="w-[8%] px-3 py-2 font-medium">Líneas</th>
                <th className="w-[15%] px-3 py-2 font-medium" aria-label="Recomendación" />
              </tr>
            ) : (
              <tr>
                <th className="w-[22%] px-3 py-2 font-medium">Alternativa</th>
                <th className="w-[22%] px-3 py-2 font-medium">Revisión sin ejecutar</th>
                <th className="w-[28%] px-3 py-2 font-medium">Pruebas ejecutadas</th>
                <th className="w-[12%] px-3 py-2 font-medium">Líneas</th>
                <th className="w-[16%] px-3 py-2 font-medium" aria-label="Recomendación" />
              </tr>
            )}
          </thead>
          <tbody>
            {respuesta.alternativas.map((alternativa, indice) => (
              <tr
                key={alternativa.id}
                className={`border-t border-borde ${activa === alternativa.id ? "bg-superficie-suave" : ""}`}
              >
                <td className="px-3 py-3">
                  <button
                    type="button"
                    className="text-left font-medium text-marca underline-offset-2 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco"
                    onClick={() => seleccionar(alternativa.id)}
                  >
                    {nombreAlternativa(alternativa, indice)}
                  </button>
                </td>
                <td className="px-3 py-3 text-texto-secundario">{resumenRevision(alternativa)}</td>
                <td className="px-3 py-3 text-texto-secundario">{resumenValidacion(alternativa)}</td>
                {conTiempos ? (
                  <td className="px-3 py-3">
                    <CeldaTiempo alternativa={alternativa} />
                  </td>
                ) : null}
                <td className="px-3 py-3 tabular-nums text-texto-secundario">{alternativa.lineas_cambiadas}</td>
                <td className="px-3 py-3">
                  {alternativa.recomendada ? (
                    <span className="whitespace-nowrap text-meta font-semibold text-marca">★ Recomendada</span>
                  ) : null}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="grid gap-2 sm:hidden">
        {respuesta.alternativas.map((alternativa, indice) => (
          <button
            key={alternativa.id}
            type="button"
            onClick={() => seleccionar(alternativa.id)}
            className={`grid gap-2 rounded-lg border p-3 text-left focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco ${activa === alternativa.id ? "border-2 border-marca" : "border-borde"}`}
          >
            <span className="flex items-center justify-between gap-2 font-semibold text-texto">
              {nombreAlternativa(alternativa, indice)}
              {alternativa.recomendada ? <span className="text-meta text-marca">★ Recomendada</span> : null}
            </span>
            <span className="flex flex-wrap gap-2 text-meta text-texto-secundario">
              <span>{resumenRevision(alternativa)}</span>
              <span>{resumenValidacion(alternativa)}</span>
              {conTiempos ? <CeldaTiempo alternativa={alternativa} /> : null}
              <span>{alternativa.lineas_cambiadas} {alternativa.lineas_cambiadas === 1 ? "línea" : "líneas"}</span>
            </span>
          </button>
        ))}
      </div>
      <p className="text-meta text-texto-secundario">
        La recomendada es la que cumple la revisión y conserva el comportamiento; si varias lo hacen, la que cambia menos líneas. No la elige el modelo.
      </p>
    </div>
  );
}

function AlternativaContenido({
  alternativa,
  respuesta,
}: {
  alternativa: Alternativa;
  respuesta: RespuestaAlternativas;
}) {
  // En teléfono el orden es el cambio, la evidencia y al final la explicación del modelo (diseño
  // sp07 § Teléfono); en laptop la evidencia ocupa la columna derecha (SP7-A17).
  return (
    <div className="grid gap-4 md:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
      <section className="grid min-w-0 content-start gap-3" aria-labelledby={`cambio-${alternativa.id}`}>
        <h3 id={`cambio-${alternativa.id}`} className="text-h3 font-semibold text-texto">El cambio</h3>
        <BloqueCodigo
          diff={lineasDiff(alternativa.diff)}
          etiqueta={`Diff de ${alternativa.id}; no se aplica al proyecto`}
          className="max-h-72 max-w-full"
        />
      </section>
      <div className="min-w-0 md:col-start-2 md:row-span-2 md:row-start-1">
        <PorQueFunciona alternativa={alternativa} pruebas={respuesta.pruebas} />
      </div>
      <div className="min-w-0 self-start md:col-start-1 md:row-start-2">
        <ExplicacionIa alternativa={alternativa} respuesta={respuesta} />
      </div>
      <p className="self-end text-meta text-texto-secundario md:col-start-2">
        Las propuestas solo se muestran; no se aplican a tu proyecto.
      </p>
    </div>
  );
}

export function AlternativasPanel({
  proyectoId,
  hallazgo,
  estado,
  activa,
  onActivaChange,
  reintentar,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
  estado: EstadoPanel;
  activa: string | null;
  onActivaChange: (id: string) => void;
  reintentar: () => void;
}) {
  const alternativaActiva = estado.tipo === "exito"
    ? estado.respuesta.alternativas.find((alternativa) => alternativa.id === activa) ?? estado.respuesta.alternativas[0]
    : null;
  // SP8-A17.1 (AC-S7-03): sin recomendada, la pantalla dice por qué. N3 (S029-P4.1) sigue: con
  // «no se pudo validar» nunca se dice que rompen (ver lib/sin-recomendada.ts).
  const sinRecomendada = estado.tipo === "exito" ? razonSinRecomendada(estado.respuesta.alternativas) : null;

  return (
    <>
      <DialogHeader>
        <DialogTitle>Correcciones propuestas</DialogTitle>
        <DialogDescription>
          {estado.tipo === "exito"
            ? `${estado.respuesta.alternativas.length === 1 ? "La IA propuso 1 alternativa" : `La IA propuso ${estado.respuesta.alternativas.length} alternativas`}; Sentinels revisó y probó cada una.`
            : `Corrección propuesta para ${hallazgo.archivo}:${hallazgo.linea}.`}
        </DialogDescription>
      </DialogHeader>
      {estado.tipo === "cargando" ? (
        <div className="grid gap-3 py-4">
          <p className="text-cuerpo text-texto-secundario">Proponiendo alternativas…</p>
          <EstadoConsultandoIa />
        </div>
      ) : null}
      {estado.tipo === "error" ? (
        <ErrorAlternativas error={estado.error} proyectoId={proyectoId} hallazgo={hallazgo} reintentar={reintentar} />
      ) : null}
      {estado.tipo === "exito" && alternativaActiva ? (
        <div className="grid gap-4">
          <div className="flex flex-wrap items-center gap-3 text-meta text-texto-secundario">
            <span className="font-mono">{hallazgo.regla}</span>
            <span>{hallazgo.mensaje}</span>
          </div>
          {sinRecomendada ? (
            <Alert estado="aviso">
              <AlertDescription>
                <strong>{sinRecomendada.titulo}</strong>
                <p>{sinRecomendada.texto}</p>
              </AlertDescription>
            </Alert>
          ) : null}
          <Comparacion respuesta={estado.respuesta} activa={alternativaActiva.id} seleccionar={onActivaChange} />
          <Tabs value={alternativaActiva.id} onValueChange={onActivaChange}>
            <TabsList className="overflow-x-auto">
              {estado.respuesta.alternativas.map((alternativa, indice) => (
                <TabsTrigger key={alternativa.id} value={alternativa.id}>
                  {nombreAlternativa(alternativa, indice)}
                  {alternativa.recomendada ? <span className="text-meta">★ Recomendada</span> : null}
                </TabsTrigger>
              ))}
            </TabsList>
            {estado.respuesta.alternativas.map((alternativa) => (
              <TabsContent key={alternativa.id} value={alternativa.id}>
                <AlternativaContenido alternativa={alternativa} respuesta={estado.respuesta} />
              </TabsContent>
            ))}
          </Tabs>
          <p className="text-meta text-texto-secundario">Modelo: <span className="font-mono">{estado.respuesta.modelo}</span> · Versión: <span className="font-mono">{estado.respuesta.version}</span></p>
        </div>
      ) : null}
    </>
  );
}

export function AlternativasDialog({
  proyectoId,
  hallazgo,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
}) {
  const [estado, setEstado] = useState<EstadoPanel>({ tipo: "inactivo" });
  const [abierto, setAbierto] = useState(false);
  const [activa, setActiva] = useState<string | null>(null);
  const solicitudEnCurso = useRef(false);

  async function proponer() {
    await ejecutarConsultaUnaVez(solicitudEnCurso, async () => {
      setAbierto(true);
      setEstado({ tipo: "cargando" });
      try {
        const resultado = await solicitarAlternativas(proyectoId, hallazgo);
        avisarConsultaIa();
        if (resultado.ok) {
          setActiva(resultado.alternativas.alternativas[0]?.id ?? null);
          setEstado({ tipo: "exito", respuesta: resultado.alternativas });
        } else {
          setEstado({ tipo: "error", error: resultado });
        }
      } finally {
        setEstado((actual) => actual.tipo === "cargando" ? { tipo: "inactivo" } : actual);
      }
    });
  }

  return (
    <Dialog open={abierto} onOpenChange={setAbierto}>
      <DialogTrigger asChild>
        <Button type="button" variant="secundario" onClick={proponer} disabled={estado.tipo === "cargando"} aria-busy={estado.tipo === "cargando"}>
          {estado.tipo === "cargando" ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
          {estado.tipo === "cargando" ? "Proponiendo alternativas…" : "Proponer alternativas"}
        </Button>
      </DialogTrigger>
      <DialogContent className="w-[min(1040px,calc(100%-2rem))] max-h-[calc(100dvh-2rem)] overflow-y-auto max-sm:top-0 max-sm:left-0 max-sm:h-dvh max-sm:w-full max-sm:max-w-none max-sm:translate-x-0 max-sm:translate-y-0 max-sm:rounded-none max-sm:p-4">
        <DialogClose asChild>
          <Button type="button" variant="fantasma" className="hidden self-start px-0 max-sm:inline-flex">← Volver</Button>
        </DialogClose>
        <AlternativasPanel
          proyectoId={proyectoId}
          hallazgo={hallazgo}
          estado={estado}
          activa={activa}
          onActivaChange={setActiva}
          reintentar={proponer}
        />
      </DialogContent>
    </Dialog>
  );
}

export function PropuestaCorreccion({
  proyectoId,
  hallazgo,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
}) {
  return (
    <section className="grid gap-3 border-t border-borde pt-4" aria-labelledby="titulo-correccion">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 id="titulo-correccion" className="text-h3 font-semibold text-marca">Proponer alternativas</h3>
        <SelectorModeloIa />
      </div>
      <AlternativasDialog proyectoId={proyectoId} hallazgo={hallazgo} />
      <p className="text-meta text-texto-secundario">{textoConsumoIa()}</p>
    </section>
  );
}
