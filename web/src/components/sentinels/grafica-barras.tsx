import { cn } from "@/lib/utils";
import { BadgeSeveridad, SEVERIDADES, type Severidad } from "@/components/sentinels/badge-severidad";

// Barras horizontales desde cero con etiqueta directa (design/sistema.md §8).
// Dos usos que no se mezclan: por severidad (único lugar con colores de severidad,
// con nombre y muescas) y por categoría (paleta categórica grafica-1…5).
const RELLENO_CATEGORICO = ["bg-grafica-1", "bg-grafica-2", "bg-grafica-3", "bg-grafica-4", "bg-grafica-5"] as const;

type Fila = { etiqueta: React.ReactNode; valor: number; relleno: string };

function Barras({ titulo, filas, nota }: { titulo: string; filas: Fila[]; nota?: string }) {
  const maximo = Math.max(1, ...filas.map((f) => f.valor));
  return (
    <figure className="m-0">
      <figcaption className="mb-3 text-h3 font-semibold text-texto">{titulo}</figcaption>
      <dl className="m-0 grid gap-0 tabular-nums">
        {filas.map((f, i) => (
          <div key={i} className="grid h-7 grid-cols-[150px_1fr_32px] items-center gap-3">
            <dt className="min-w-0">{f.etiqueta}</dt>
            <dd className="m-0 contents">
              <span aria-hidden="true" className="h-3 rounded-xs bg-superficie-suave">
                <span className={cn("block h-3 rounded-xs", f.relleno)} style={{ width: `${(f.valor / maximo) * 100}%` }} />
              </span>
              <span className="text-right font-semibold text-texto">{f.valor}</span>
            </dd>
          </div>
        ))}
      </dl>
      {nota ? <p className="mt-3 text-meta text-texto-suave">{nota}</p> : null}
    </figure>
  );
}

export function GraficaSeveridad({
  titulo,
  conteos,
  nota,
}: {
  titulo: string;
  conteos: Record<Severidad, number>;
  nota?: string;
}) {
  const orden: Severidad[] = ["critica", "alta", "media", "baja"];
  return (
    <Barras
      titulo={titulo}
      nota={nota}
      filas={orden.map((nivel) => ({
        etiqueta: <BadgeSeveridad nivel={nivel} />,
        valor: conteos[nivel],
        relleno: SEVERIDADES[nivel].relleno,
      }))}
    />
  );
}

export function GraficaCategorias({
  titulo,
  datos,
  nota,
}: {
  titulo: string;
  datos: { etiqueta: string; valor: number }[];
  nota?: string;
}) {
  return (
    <Barras
      titulo={titulo}
      nota={nota}
      filas={datos.map((d, i) => ({
        etiqueta: <span className="block truncate text-texto-secundario" title={d.etiqueta}>{d.etiqueta}</span>,
        valor: d.valor,
        relleno: RELLENO_CATEGORICO[i % RELLENO_CATEGORICO.length],
      }))}
    />
  );
}
