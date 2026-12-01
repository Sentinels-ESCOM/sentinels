import { CircleCheck, CircleHelp, CircleX } from "lucide-react";
import { BloqueCodigo } from "@/components/sentinels/bloque-codigo";
import { TiemposAlternativaCard } from "@/components/sentinels/tiempos-alternativa";
import type { Alternativa, PruebasAlternativas, ValidacionAlternativa } from "@/lib/alternativas";
import {
  contenidoPruebas,
  listaPruebas,
  muestraCifras,
  nombresDePruebas,
  textoMotivo,
  textoOrigen,
  tituloResultado,
} from "@/lib/por-que-funciona";
import { cn } from "@/lib/utils";

// Sección «¿Por qué funciona?» (SP7-A17, diseño sp07: columna derecha de cada alternativa).
// Solo evidencia que comprobó Sentinels: la revisión sin ejecutar (`veredicto.criterios`) y las
// pruebas ejecutadas en el entorno aislado (`validacion`). La explicación del modelo va aparte, en
// la columna izquierda con su `[IA]` y «sin validar» (A17.1).

const ICONO = "size-4 shrink-0 stroke-[1.75]";

export function PorQueFunciona({
  alternativa,
  pruebas,
}: {
  alternativa: Alternativa;
  pruebas: PruebasAlternativas;
}) {
  const titulo = `por-que-${alternativa.id}`;
  return (
    <section className="grid min-w-0 content-start gap-3" aria-labelledby={titulo}>
      <h3 id={titulo} className="text-h3 font-semibold text-texto">
        ¿Por qué funciona?
      </h3>
      <div className="min-w-0 rounded-md border border-borde bg-superficie">
        <p className="border-b border-borde bg-superficie-suave px-4 py-3 text-meta text-texto-secundario">
          <strong className="text-cuerpo font-semibold text-texto">Evidencia</strong> · lo comprobó Sentinels, no el
          modelo
        </p>
        <RevisionSinEjecutar alternativa={alternativa} />
        <PruebasEjecutadas validacion={alternativa.validacion} pruebas={pruebas} />
      </div>
      {/* SP8-A15: solo las alternativas de optimización traen `tiempos` (contrato v0.8). */}
      {alternativa.tiempos ? <TiemposAlternativaCard tiempos={alternativa.tiempos} /> : null}
    </section>
  );
}

function RevisionSinEjecutar({ alternativa }: { alternativa: Alternativa }) {
  const { veredicto } = alternativa;
  return (
    <section className="grid gap-3 border-b border-borde p-4" aria-label="Revisión sin ejecutar">
      <h4 className="text-cuerpo font-semibold text-texto">1 · Revisión sin ejecutar</h4>
      {veredicto.criterios && veredicto.criterios.length > 0 ? (
        <ul className="grid gap-3">
          {veredicto.criterios.map((criterio) => (
            <li key={criterio.nombre} className="flex min-w-0 gap-2">
              <Marca bien={criterio.cumple} />
              <span className="grid min-w-0">
                <span className="text-cuerpo font-medium text-texto">
                  {criterio.nombre}
                  <span className="sr-only">{criterio.cumple ? " (cumple)" : " (no cumple)"}</span>
                </span>
                {criterio.detalle ? (
                  <span className="text-meta break-words text-texto-secundario">{criterio.detalle}</span>
                ) : null}
              </span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="flex gap-2 text-cuerpo text-texto">
          <Marca bien={veredicto.cumple} />
          {veredicto.resumen ?? (veredicto.cumple ? "Cumple 3 de 3" : "No cumple la revisión")}
        </p>
      )}
    </section>
  );
}

function PruebasEjecutadas({
  validacion,
  pruebas,
}: {
  validacion: ValidacionAlternativa;
  pruebas: PruebasAlternativas;
}) {
  const conCifras = muestraCifras(validacion);
  const lista = listaPruebas(validacion, pruebas);
  const contenido = contenidoPruebas(pruebas);
  const origen = textoOrigen(pruebas);

  return (
    <section className="grid gap-3 p-4" aria-label="Pruebas ejecutadas en el entorno aislado">
      <h4 className="text-cuerpo font-semibold text-texto">2 · Pruebas ejecutadas en el entorno aislado</h4>
      <Franja validacion={validacion} />

      {conCifras ? (
        <>
          <div className="grid grid-cols-2 gap-2 tabular-nums">
            <Cifra
              valor={`${validacion.pasan_original} de ${validacion.total}`}
              texto="pasan con el código original"
            />
            <Cifra
              valor={`${validacion.pasan_corregido} de ${validacion.total}`}
              texto="pasan con la corrección"
              mal={validacion.pasan_corregido < validacion.total}
            />
          </div>
          {lista.length > 0 ? (
            <ul className="grid gap-1.5" aria-label="Pruebas">
              {lista.map((prueba) => (
                <li key={prueba.nombre} className="flex min-w-0 items-center gap-2">
                  <Marca bien={prueba.resultado === "pasa"} />
                  <span
                    className={cn(
                      "min-w-0 font-mono text-meta break-all",
                      prueba.resultado === "rota" ? "text-error" : "text-texto",
                    )}
                  >
                    {prueba.nombre}
                    <span className="sr-only">{prueba.resultado === "rota" ? " (se rompe)" : " (pasa)"}</span>
                  </span>
                </li>
              ))}
            </ul>
          ) : null}
          {origen ? <p className="text-meta text-texto-secundario">{origen}</p> : null}
          {contenido ? (
            <details className="min-w-0">
              <summary className="cursor-pointer text-cuerpo font-medium text-texto focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco">
                Ver el archivo de pruebas ({cuantas(nombresDePruebas(contenido).length)})
              </summary>
              <BloqueCodigo
                lineas={contenido.split("\n").map((texto, i) => ({ numero: i + 1, texto }))}
                etiqueta="Archivo de pruebas ejecutado en el entorno aislado"
                className="mt-2 max-h-72 max-w-full"
              />
            </details>
          ) : pruebas?.archivo ? (
            <p className="text-meta break-all text-texto-secundario">
              Archivo de pruebas: <span className="font-mono">{pruebas.archivo}</span>
            </p>
          ) : null}
        </>
      ) : null}
    </section>
  );
}

function Franja({ validacion }: { validacion: ValidacionAlternativa }) {
  const titulo = tituloResultado(validacion);
  if (validacion.estado === "conserva") {
    return (
      <p className="flex items-center gap-2 rounded-md bg-exito-suave px-3 py-2.5 text-cuerpo font-semibold text-exito">
        <CircleCheck aria-hidden className={ICONO} />
        {titulo}
      </p>
    );
  }
  if (validacion.estado === "rompe") {
    return (
      <p className="flex items-center gap-2 rounded-md bg-error-suave px-3 py-2.5 text-cuerpo font-semibold text-error">
        <CircleX aria-hidden className={ICONO} />
        {titulo}
      </p>
    );
  }
  return (
    <div className="flex gap-2 rounded-md border border-borde bg-superficie-suave px-3 py-2.5">
      <CircleHelp aria-hidden className={cn(ICONO, "mt-0.5 text-texto-terciario")} />
      <p className="grid min-w-0">
        <strong className="text-cuerpo font-semibold text-texto">{titulo}</strong>
        <span className="text-meta break-words text-texto-secundario">
          {textoMotivo(validacion.motivo)} La revisión sin ejecutar sí se hizo.
        </span>
      </p>
    </div>
  );
}

function Cifra({ valor, texto, mal = false }: { valor: string; texto: string; mal?: boolean }) {
  return (
    <p className="grid min-w-0 rounded-md border border-borde p-3">
      <strong className={cn("text-h3 font-semibold", mal ? "text-error" : "text-texto")}>{valor}</strong>
      <span className="text-meta text-texto-secundario">{texto}</span>
    </p>
  );
}

function Marca({ bien }: { bien: boolean }) {
  return bien ? (
    <CircleCheck aria-hidden className={cn(ICONO, "mt-0.5 text-exito")} />
  ) : (
    <CircleX aria-hidden className={cn(ICONO, "mt-0.5 text-error")} />
  );
}

function cuantas(n: number) {
  return n === 1 ? "1 prueba" : `${n} pruebas`;
}
