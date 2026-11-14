import { anchosBarras, resumenTiempos, textoCorridas, textoMs, type TiemposAlternativa } from "@/lib/tiempos";
import { cn } from "@/lib/utils";

// SP8-A15 · RF-20: tarjeta «Tiempos» bajo las pruebas ejecutadas en «¿Por qué funciona?» (diseño
// design/pantallas/sp08 §4). Los tiempos los midió el entorno aislado (SP8-A07), nunca el modelo.
// Cuatro casos: mejora, más lenta (en `aviso`), y «No medido» con su motivo (sin entrada fija o sin
// entorno aislado). «No medido» no lleva cifras ni barras.

export function TiemposAlternativaCard({ tiempos }: { tiempos: TiemposAlternativa }) {
  const resumen = resumenTiempos(tiempos);
  return (
    <section className="min-w-0 rounded-md border border-borde bg-superficie" aria-label="Tiempos antes y después">
      <p className="border-b border-borde bg-superficie-suave px-4 py-3 text-meta text-texto-secundario">
        <strong className="text-cuerpo font-semibold text-texto">Tiempos</strong> · los midió Sentinels en el
        entorno aislado, no el modelo
      </p>
      <div className="grid gap-3 p-4">
        {resumen.tipo === "no-medido" ? (
          <p className="flex min-w-0 flex-wrap items-baseline gap-x-2 rounded-md border border-borde bg-superficie-suave px-3 py-2.5 text-cuerpo">
            <strong className="font-semibold text-texto">{resumen.titulo}</strong>
            <span className="min-w-0 break-words text-texto-secundario">{resumen.motivo}</span>
          </p>
        ) : null}
        {tiempos.estado === "medido" && resumen.tipo !== "no-medido" ? (
          <>
            {resumen.tipo === "mejora" ? (
              <p className="flex min-w-0 flex-wrap items-baseline gap-x-3 rounded-md bg-exito-suave px-3 py-2.5 text-cuerpo text-exito">
                <strong className="font-semibold">{resumen.titulo}</strong>
                <span className="tabular-nums">{resumen.detalle}</span>
              </p>
            ) : (
              <p className="rounded-md border border-aviso bg-aviso-suave px-3 py-2.5 text-cuerpo font-semibold text-aviso">
                {resumen.titulo}
              </p>
            )}
            <Barras tiempos={tiempos} mejora={resumen.tipo === "mejora"} />
            <p className="text-meta text-texto-secundario">
              Mediana de <strong className="font-semibold text-texto">{textoCorridas(tiempos.corridas)}</strong> con la
              misma entrada. Medido en el entorno aislado.
              {tiempos.motivo ? <> {tiempos.motivo}</> : null}
            </p>
          </>
        ) : null}
      </div>
    </section>
  );
}

function Barras({
  tiempos,
  mejora,
}: {
  tiempos: Extract<TiemposAlternativa, { estado: "medido" }>;
  mejora: boolean;
}) {
  const anchos = anchosBarras(tiempos);
  const filas = [
    { etiqueta: "Original", ms: tiempos.original_ms, ancho: anchos.original, color: "bg-texto-terciario" },
    {
      etiqueta: "Esta alternativa",
      ms: tiempos.optimizada_ms,
      ancho: anchos.optimizada,
      color: mejora ? "bg-exito" : "bg-aviso",
    },
  ];
  return (
    <div className="grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-x-3 gap-y-2">
      {filas.map((fila) => (
        <div key={fila.etiqueta} className="contents">
          <span className="text-cuerpo text-texto">{fila.etiqueta}</span>
          <span aria-hidden className="block h-2.5 min-w-0">
            <span className={cn("block h-full rounded-full", fila.color)} style={{ width: `${fila.ancho}%` }} />
          </span>
          <span className="text-right font-mono text-meta tabular-nums text-texto">{textoMs(fila.ms)}</span>
        </div>
      ))}
    </div>
  );
}
