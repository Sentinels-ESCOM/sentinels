import { cn } from "@/lib/utils";
import { SEVERIDADES, type Severidad } from "@/components/sentinels/badge-severidad";

// Bloque de código (design/componentes.md § Bloque de código; sistema.md §4): en
// claro es lo más oscuro de la página; en oscuro es un hueco un paso más oscuro que
// el lienzo con anillo de 1 px `codigo-borde`. El diff siempre lleva `−`/`+` al
// inicio: el color no es lo único que dice qué se borró y qué se agregó.
export type LineaCodigo = { numero: number; texto: string; resaltada?: boolean };
export type LineaDiff = { tipo: "-" | "+" | " "; texto: string };

const marcaSeveridad: Record<Severidad, string> = {
  critica: "border-critica",
  alta: "border-alta",
  media: "border-media",
  baja: "border-baja",
};

export function BloqueCodigo({
  lineas = [],
  diff = [],
  severidad,
  etiqueta,
  className,
}: {
  lineas?: LineaCodigo[];
  diff?: LineaDiff[];
  /** Severidad del hallazgo: colorea la marca izquierda de 2 px de las líneas resaltadas. */
  severidad?: Severidad;
  /** Nombre accesible, p. ej. «app/alumnos.py, líneas 116 a 119». */
  etiqueta?: string;
  className?: string;
}) {
  const marca = severidad ? marcaSeveridad[severidad] : "border-transparent";
  return (
    <pre
      aria-label={etiqueta}
      className={cn(
        "overflow-auto rounded-md bg-codigo-fondo py-3 font-mono text-codigo text-codigo-texto ring-1 ring-codigo-borde",
        className,
      )}
    >
      <code className="grid min-w-max grid-cols-[48px_1fr]">
        {lineas.map((l) => (
          <Fila
            key={`l${l.numero}`}
            margen={String(l.numero)}
            texto={l.texto}
            resaltada={l.resaltada}
            marca={marca}
            titulo={l.resaltada && severidad ? `Línea del hallazgo (${SEVERIDADES[severidad].texto})` : undefined}
          />
        ))}
        {diff.map((d, i) => (
          <Fila
            key={`d${i}`}
            margen={d.tipo === "-" ? "−" : d.tipo === "+" ? "+" : " "}
            texto={`${d.tipo} ${d.texto}`}
            claseTexto={
              d.tipo === "-"
                ? "text-codigo-borrado"
                : d.tipo === "+"
                  ? "text-codigo-agregado"
                  : "text-codigo-texto"
            }
          />
        ))}
      </code>
    </pre>
  );
}

function Fila({
  margen,
  texto,
  resaltada = false,
  marca = "border-transparent",
  claseTexto,
  titulo,
}: {
  margen: string;
  texto: string;
  resaltada?: boolean;
  marca?: string;
  claseTexto?: string;
  titulo?: string;
}) {
  return (
    <>
      <span
        aria-hidden="true"
        className={cn(
          "border-l-2 pr-3 text-right text-codigo-numero select-none",
          resaltada ? cn("bg-codigo-linea-resaltada", marca) : "border-transparent",
        )}
      >
        {margen}
      </span>
      <span title={titulo} className={cn("pr-4 whitespace-pre", resaltada && "bg-codigo-linea-resaltada", claseTexto)}>
        {texto}
      </span>
    </>
  );
}
