"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { rutaEditorDeContexto } from "@/lib/ruta-contexto";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { avisarConsultaIa, consultarCuotaIa, textoConsumoIa } from "@/lib/cuota-ia";
import {
  probarReglaEnProyecto,
  formatearTokens,
  ESTADOS_DISEÑO,
  type CoincidenciaRegla,
} from "@/lib/reglas-probar";

export interface ProbarReglaAhoraProps {
  proyectoId: string;
  /** Permite inyectar la cuota inicial o restante; si no se provee, se consulta. */
  cuotaRestantesInicial?: number;
  cuotaLimiteInicial?: number;
}

type EstadoResultado =
  | { tipo: "inactivo" }
  | { tipo: "cargando" }
  | {
      tipo: "exito";
      coincidencias: CoincidenciaRegla[];
      modelo: string;
      version: string;
      tokens: number | Record<string, number>;
      archivos_revisados?: number;
      archivos_omitidos?: number;
    }
  | {
      tipo: "sin-coincidencias";
      modelo: string;
      version: string;
      tokens: number | Record<string, number>;
      archivos_revisados?: number;
      archivos_omitidos?: number;
    }
  | {
      tipo: "error";
      codigo: string;
      titulo: string;
      texto: string;
      boton?: string;
      es403?: boolean;
    };

/** «Editar contexto»: lleva al editor del texto (S043-P8), no a /contexto (procesar). */
export function EnlaceEditarContexto({ proyectoId }: { proyectoId: string }) {
  return (
    <Link href={rutaEditorDeContexto(proyectoId)} className="font-medium underline hover:text-texto">
      «Editar contexto»
    </Link>
  );
}

type EstadoError = Extract<EstadoResultado, { tipo: "error" }>;

/** La tarjeta de error de «Probar una regla». Aparte para probarla (S043-P8): el código de la API
 *  (p. ej. ia_no_responde) NO se muestra; va en data-codigo para soporte. */
export function TarjetaErrorRegla({
  estado,
  proyectoId,
  onReintentar,
}: {
  estado: EstadoError;
  proyectoId: string;
  onReintentar: () => void;
}) {
  return (
    <div
      role="alert"
      aria-live="assertive"
      // S043-P8: el código (p. ej. ia_no_responde) no se muestra al usuario; queda aquí para soporte.
      data-codigo={estado.codigo}
      className="flex flex-col gap-2.5 rounded-xl border border-borde bg-superficie p-4"
    >
      <div className="flex items-center gap-2">
        <h3 className="m-0 text-[15px] font-semibold leading-5 text-texto">
          {estado.titulo}
        </h3>
      </div>
      <p className="m-0 text-cuerpo text-texto-secundario">{estado.texto}</p>

      {estado.es403 && (
        <div>
          <Button asChild variant="secundario" size="sm">
            <Link
              href={`/proyectos/${encodeURIComponent(
                proyectoId
              )}/contexto?volver=${encodeURIComponent(
                `/proyectos/${proyectoId}/reglas`
              )}`}
            >
              {estado.boton || "Revisar y aceptar"}
            </Link>
          </Button>
        </div>
      )}

      {!estado.es403 && estado.boton && (
        <div>
          <Button
            type="button"
            variant="secundario"
            size="sm"
            onClick={onReintentar}
          >
            {estado.boton}
          </Button>
        </div>
      )}
    </div>
  );
}

export function ProbarReglaAhora({
  proyectoId,
  cuotaRestantesInicial,
  cuotaLimiteInicial,
}: ProbarReglaAhoraProps) {
  const [regla, setRegla] = useState("");
  const [estado, setEstado] = useState<EstadoResultado>({ tipo: "inactivo" });
  const [consultasDisponibles, setConsultasDisponibles] = useState<number | null>(
    typeof cuotaRestantesInicial === "number" ? cuotaRestantesInicial : null
  );

  // S042-P3 (T09.7): el límite sale de GET /cuota; si no se conoce, el texto va sin número.
  const [limite, setLimite] = useState<number | null>(
    typeof cuotaLimiteInicial === "number" ? cuotaLimiteInicial : null
  );

  useEffect(() => {
    let activo = true;
    if (typeof cuotaRestantesInicial !== "number" || typeof cuotaLimiteInicial !== "number") {
      consultarCuotaIa().then((res) => {
        if (!activo) return;
        if (res.tipo === "lista") {
          if (typeof cuotaRestantesInicial !== "number") setConsultasDisponibles(res.cuota.restantes);
          if (typeof cuotaLimiteInicial !== "number") setLimite(res.cuota.limite);
        }
      });
    }
    return () => {
      activo = false;
    };
  }, [cuotaRestantesInicial, cuotaLimiteInicial]);

  const longitud = regla.length;
  const reglaValida = longitud > 0 && longitud <= 300;
  const excedido = longitud > 300;

  async function ejecutarPrueba() {
    if (!reglaValida) return;
    setEstado({ tipo: "cargando" });

    const res = await probarReglaEnProyecto(proyectoId, regla);
    avisarConsultaIa();

    if (res.ok) {
      if (typeof consultasDisponibles === "number" && consultasDisponibles > 0) {
        setConsultasDisponibles(consultasDisponibles - 1);
      }

      if (res.coincidencias.length === 0) {
        setEstado({
          tipo: "sin-coincidencias",
          modelo: res.modelo,
          version: res.version,
          tokens: res.tokens,
          archivos_revisados: res.archivos_revisados,
          archivos_omitidos: res.archivos_omitidos,
        });
      } else {
        setEstado({
          tipo: "exito",
          coincidencias: res.coincidencias,
          modelo: res.modelo,
          version: res.version,
          tokens: res.tokens,
          archivos_revisados: res.archivos_revisados,
          archivos_omitidos: res.archivos_omitidos,
        });
      }
    } else {
      setEstado({
        tipo: "error",
        codigo: res.codigo,
        titulo: res.titulo,
        texto: res.texto,
        boton: res.boton,
        es403: res.tipo === "sin-aceptacion",
      });
    }
  }

  const textoConsultas =
    textoConsumoIa(consultasDisponibles, limite);

  return (
    <section
      aria-labelledby="t-probar"
      className="flex flex-col gap-3.5 rounded-xl border border-dashed border-aviso bg-superficie p-5"
    >
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-mono text-xs font-semibold text-aviso">[IA]</span>
        <h2 id="t-probar" className="m-0 text-[17px] font-semibold leading-6 text-texto">
          Probar una regla ahora
        </h2>
      </div>

      <p className="m-0 max-w-[72ch] text-cuerpo text-texto-secundario">
        Escribe una regla que no esté en tu contexto y la IA revisa el proyecto contra ella. Lo
        que encuentre es una sugerencia: no se guarda como hallazgo ni cambia los conteos del
        tablero.
      </p>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="regla-ahora-input" className="text-meta font-medium text-texto">
          Regla a comprobar
        </label>
        <textarea
          id="regla-ahora-input"
          rows={3}
          value={regla}
          onChange={(e) => setRegla(e.target.value)}
          placeholder="Ej. Todo descuento mayor al 20 % debe pedir la autorización de un gerente."
          aria-invalid={excedido}
          className="w-full resize-y rounded-lg border border-borde-control bg-superficie px-3 py-2.5 font-sans text-cuerpo text-texto placeholder:text-texto-suave focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco aria-invalid:border-peligro"
        />
        <div className="flex items-center justify-between text-xs text-texto-terciario">
          <span>{textoConsultas}</span>
          <span
            className={`font-mono tabular-nums ${
              excedido ? "font-semibold text-peligro" : "text-texto-terciario"
            }`}
          >
            {longitud} / 300
          </span>
        </div>
      </div>

      <div>
        <Button
          type="button"
          variant="primario"
          disabled={!reglaValida || estado.tipo === "cargando"}
          aria-busy={estado.tipo === "cargando"}
          onClick={ejecutarPrueba}
        >
          {estado.tipo === "cargando" ? "Probando regla con IA…" : "Probar regla"}
        </Button>
      </div>

      {estado.tipo === "exito" && (
        <div
          role="status"
          aria-live="polite"
          className="flex flex-col gap-2.5 border-t border-borde pt-3.5"
        >
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="m-0 text-sm font-semibold text-texto">
              {estado.coincidencias.length === 1
                ? "1 lugar donde la regla podría no cumplirse"
                : `${estado.coincidencias.length} lugares donde la regla podría no cumplirse`}
            </h3>
            <BadgeIa estado="sin-validar" />
            <span className="ml-auto font-mono text-xs text-texto-terciario">
              {estado.modelo} · {formatearTokens(estado.tokens)}
            </span>
          </div>

          <ul className="m-0 list-none overflow-hidden rounded-lg border border-borde bg-superficie p-0 divide-y divide-borde">
            {estado.coincidencias.map((c, idx) => (
              <li
                key={`${c.archivo}-${c.linea}-${idx}`}
                className="grid grid-cols-1 gap-1 p-3 md:grid-cols-[minmax(0,260px)_minmax(0,1fr)] md:gap-4"
              >
                <span className="break-words font-mono text-[13px] font-medium text-marca">
                  {c.archivo}:{c.linea}
                </span>
                <span className="text-cuerpo text-texto-secundario">{c.razon}</span>
              </li>
            ))}
          </ul>

          {typeof estado.archivos_revisados === "number" && (
            <p className="m-0 text-xs text-texto-terciario">
              Se revisaron {estado.archivos_revisados}{" "}
              {estado.archivos_revisados === 1 ? "archivo" : "archivos"}
              {typeof estado.archivos_omitidos === "number" && estado.archivos_omitidos > 0
                ? ` (${estado.archivos_omitidos} se saltaron por exceder el presupuesto de tokens)`
                : "."}
            </p>
          )}

          <p className="m-0 text-xs text-texto-terciario">
            Para conservar esta regla, agrégala a tu contexto con{" "}
            <EnlaceEditarContexto proyectoId={proyectoId} />
            .
          </p>
        </div>
      )}

      {estado.tipo === "sin-coincidencias" && (
        <div
          role="status"
          aria-live="polite"
          className="flex flex-col gap-2.5 rounded-lg border border-borde bg-superficie p-4"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs text-texto-terciario">0</span>
            <h3 className="m-0 text-[15px] font-semibold leading-5 text-texto">
              {ESTADOS_DISEÑO["0"].titulo}
            </h3>
            <BadgeIa estado="sin-validar" />
            <span className="ml-auto font-mono text-xs text-texto-terciario">
              {estado.modelo} · {formatearTokens(estado.tokens)}
            </span>
          </div>
          <p className="m-0 text-cuerpo text-texto-secundario">{ESTADOS_DISEÑO["0"].texto}</p>
        </div>
      )}

      {estado.tipo === "error" && (
        <TarjetaErrorRegla estado={estado} proyectoId={proyectoId} onReintentar={ejecutarPrueba} />
      )}
    </section>
  );
}
