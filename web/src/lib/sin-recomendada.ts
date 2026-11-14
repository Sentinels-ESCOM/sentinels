import type { Alternativa } from "@/lib/alternativas";

// SP8-A17.1 (AC-S7-03): cuando ninguna alternativa trae «★ Recomendada», la pantalla dice por qué.
// La regla de la recomendada es de la API (ADR-0011: cumple las tres revisiones y conserva); aquí
// solo se explica el resultado, nunca se elige otra.
//
// Caso «todas rompen»: título y texto del diseño (design/pantallas/sp07, «Ninguna se puede
// recomendar»). N3 (S029-P4.1): «no se pudo validar» no es «rompe», así que con validaciones
// que no se pudieron hacer se usa el otro texto y nunca se dice que rompen.
//
// PROVISIONAL: el diseño solo trae el texto de «todas rompen». El título «Ninguna alternativa se
// puede recomendar» es el nombre del estado en el diseño; el cuerpo de los demás casos está en
// TEXTOS_PROVISIONALES y espera la confirmación del equipo de diseño.

export const TITULO_NINGUNA_CONSERVA = "Ninguna alternativa conserva el comportamiento";
export const TITULO_NINGUNA_RECOMENDABLE = "Ninguna alternativa se puede recomendar";
const CIERRE = "Revisa los cambios con cuidado o corrige el hallazgo a mano.";

export const TEXTOS_PROVISIONALES = {
  regla: "La recomendada debe cumplir las tres revisiones y conservar el comportamiento con pruebas ejecutadas",
};

export type RazonSinRecomendada = { titulo: string; texto: string };

function plural(n: number, uno: string, varios: string) {
  return n === 1 ? uno : varios;
}

/** Por qué no hay recomendada; `null` si alguna lo es (o si no hay alternativas). */
export function razonSinRecomendada(
  alternativas: Pick<Alternativa, "recomendada" | "veredicto" | "validacion">[],
): RazonSinRecomendada | null {
  const n = alternativas.length;
  if (n === 0 || alternativas.some((a) => a.recomendada)) return null;

  const rompen = alternativas.filter((a) => a.validacion.estado === "rompe").length;
  const sinValidar = alternativas.filter((a) => a.validacion.estado === "no se pudo validar").length;
  const noCumplen = alternativas.filter(
    (a) => a.validacion.estado === "conserva" && a.veredicto.cumple !== true,
  ).length;
  // Una que cumple y conserva debería venir recomendada; si no, la API se contradice y aquí no se
  // inventa una razón.
  if (rompen + sinValidar + noCumplen < n) return null;

  if (rompen === n) {
    const cuantas = n === 1 ? "La alternativa rompe" : `Las ${n} alternativas rompen`;
    return { titulo: TITULO_NINGUNA_CONSERVA, texto: `${cuantas} al menos una prueba. ${CIERRE}` };
  }

  let detalle: string;
  if (sinValidar === n) {
    detalle = n === 1 ? "esta no se pudo validar" : `ninguna de las ${n} se pudo validar`;
  } else {
    const partes: string[] = [];
    if (rompen) partes.push(`${rompen} ${plural(rompen, "rompe", "rompen")} al menos una prueba`);
    if (sinValidar) partes.push(`${sinValidar} no ${plural(sinValidar, "se pudo", "se pudieron")} validar`);
    if (noCumplen) partes.push(`${noCumplen} no ${plural(noCumplen, "cumple", "cumplen")} la revisión sin ejecutar`);
    detalle = partes.length > 1
      ? `${partes.slice(0, -1).join(", ")} y ${partes[partes.length - 1]}`
      : partes[0];
  }
  return {
    titulo: TITULO_NINGUNA_RECOMENDABLE,
    texto: `${TEXTOS_PROVISIONALES.regla}; ${detalle}. ${CIERRE}`,
  };
}
