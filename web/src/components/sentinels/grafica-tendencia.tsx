// Tendencia entre análisis (design/sistema.md §8): una serie en grafica-1, título y
// sin leyenda; etiqueta de dato en cada punto, nunca partida ni recortada. Con menos
// de dos análisis se muestra el número, no una línea (§13.9).
export function GraficaTendencia({
  titulo,
  puntos,
  nota,
}: {
  titulo: string;
  puntos: { etiqueta: string; valor: number }[];
  nota?: string;
}) {
  const ancho = 520;
  const alto = 190;
  const base = 150;
  const techo = 28;
  const maximo = Math.max(1, ...puntos.map((p) => p.valor));
  const paso = puntos.length > 1 ? (ancho - 80) / (puntos.length - 1) : 0;
  const coords = puntos.map((p, i) => ({
    ...p,
    x: 40 + i * paso,
    // Desde cero: el eje inferior es 0 y el máximo queda a `techo` px del borde.
    y: base - (p.valor / maximo) * (base - techo - 10),
  }));
  const descripcion = `${titulo}: ${puntos.map((p) => `${p.valor} el ${p.etiqueta}`).join(", ")}`;

  return (
    <figure className="m-0">
      <figcaption className="mb-1 text-h3 font-semibold text-texto">{titulo}</figcaption>
      {puntos.length < 2 ? (
        <p className="text-cifra font-semibold text-texto tabular-nums">{puntos[0]?.valor ?? 0}</p>
      ) : (
        <svg viewBox={`0 0 ${ancho} ${alto}`} width="100%" className="block max-w-[520px]" role="img" aria-label={descripcion}>
          <line x1="20" y1={base} x2={ancho - 20} y2={base} className="stroke-borde" strokeWidth="1" />
          <polyline
            points={coords.map((c) => `${c.x},${c.y}`).join(" ")}
            fill="none"
            className="stroke-grafica-1"
            strokeWidth="2"
          />
          {coords.map((c) => (
            <g key={c.etiqueta}>
              <circle cx={c.x} cy={c.y} r="3.5" className="fill-grafica-1" />
              <text x={c.x} y={c.y - 10} textAnchor="middle" className="fill-texto text-meta font-semibold">
                {c.valor}
              </text>
              <text x={c.x} y={base + 22} textAnchor="middle" className="fill-texto-terciario text-meta">
                {c.etiqueta}
              </text>
            </g>
          ))}
        </svg>
      )}
      {nota ? <p className="mt-1 text-meta text-texto-suave">{nota}</p> : null}
    </figure>
  );
}
