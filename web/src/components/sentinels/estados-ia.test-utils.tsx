import { renderToStaticMarkup } from "react-dom/server";
import { expect } from "vitest";
import { EstadoConsultandoIa, EstadoError } from "@/components/sentinels/indicadores-estado";
import type { EstadoErrorResuelto } from "@/lib/estado-api";

type CodigoErrorDePantalla =
  | "sin_aceptacion"
  | "sin_cuota"
  | "sin_respuesta"
  | "error_interno";

const TEXTO_POR_CODIGO: Record<CodigoErrorDePantalla, string> = {
  sin_aceptacion:
    "Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.",
  sin_cuota:
    "Usaste todas tus consultas de IA de hoy. Mañana vuelves a tenerlas. Lo que detectó el motor sigue disponible.",
  sin_respuesta:
    "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
  error_interno:
    "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.",
};

const ROL_POR_CODIGO: Record<CodigoErrorDePantalla, "alert" | "status"> = {
  sin_aceptacion: "status",
  sin_cuota: "status",
  sin_respuesta: "alert",
  error_interno: "alert",
};

export function renderEstadoError(error: EstadoErrorResuelto): string {
  return renderToStaticMarkup(
    <EstadoError
      error={error}
      proyectoId="proyecto-demo"
      volver="/proyectos/proyecto-demo/analisis"
      onAccion={() => undefined}
    />,
  );
}

export function renderEstadoConsultandoIa(): string {
  return renderToStaticMarkup(<EstadoConsultandoIa />);
}

export function afirmarEstadoErrorDeDiseno(
  markup: string,
  codigo: CodigoErrorDePantalla,
): void {
  expect(markup).toContain(TEXTO_POR_CODIGO[codigo]);
  expect(markup).toContain(`role="${ROL_POR_CODIGO[codigo]}"`);

  if (codigo === "sin_respuesta" || codigo === "error_interno") {
    expect(markup).toContain("Reintentar");
  } else {
    expect(markup).not.toContain("Reintentar");
  }
}
