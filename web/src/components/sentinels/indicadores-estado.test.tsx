import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { EstadoConsultandoIa, EstadoError } from "@/components/sentinels/indicadores-estado";

describe("EstadoError", () => {
  it("conserva el enlace de aceptación por proyecto y el regreso al origen", () => {
    const markup = renderToStaticMarkup(
      <EstadoError
        error={{ codigo: "sin_aceptacion", mensajeRespaldo: "detail antiguo" }}
        proyectoId="proyecto-1"
        volver="/proyectos/proyecto-1/analisis#hallazgo-1"
      />,
    );

    expect(markup).toContain("Para usar la IA en este proyecto");
    expect(markup).toContain("La aceptación es por proyecto");
    expect(markup).toContain("Revisar y aceptar");
    expect(markup).toContain(
      'href="/proyectos/proyecto-1/contexto?volver=%2Fproyectos%2Fproyecto-1%2Fanalisis%23hallazgo-1"',
    );
  });

  it("muestra la cuota de diseño sin ofrecer un reintento", () => {
    const onAccion = vi.fn();
    const markup = renderToStaticMarkup(
      <EstadoError
        error={{ codigo: "sin_cuota", mensajeRespaldo: "detail antiguo" }}
        onAccion={onAccion}
      />,
    );

    expect(markup).toContain("Usaste las 20 consultas de IA de hoy.");
    expect(markup).not.toContain("Reintentar");
    expect(onAccion).not.toHaveBeenCalled();
  });

  it("anuncia la consulta de IA como estado accesible", () => {
    const markup = renderToStaticMarkup(<EstadoConsultandoIa />);

    expect(markup).toContain('role="status"');
    expect(markup).toContain("Consultando a la IA…");
    expect(markup).toContain("Mientras tanto puedes seguir revisando lo que detectó el motor.");
  });

  it("conserva el texto del servidor y el reintento para error_interno", () => {
    const markup = renderToStaticMarkup(
      <EstadoError
        error={{ codigo: "error_interno", mensajeRespaldo: "El servicio no respondió." }}
        onAccion={() => undefined}
      />,
    );

    expect(markup).toContain("El servicio no respondió.");
    expect(markup).toContain("Reintentar");
    expect(markup).toContain('role="alert"');
  });

  it("usa el texto del diseño para error_interno si la API no envió detail", () => {
    const markup = renderToStaticMarkup(
      <EstadoError error={{ codigo: "error_interno", mensajeRespaldo: null }} />,
    );

    expect(markup).toContain(
      "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.",
    );
  });
});
