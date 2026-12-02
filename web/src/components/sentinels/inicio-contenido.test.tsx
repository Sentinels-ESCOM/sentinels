import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ContenidoInicio } from "./inicio-contenido";
import type { DatosInicio } from "@/lib/inicio";

// S033-P3 (SP8-A31, design/pantallas/sp08 §6). Esperados escritos a mano.
const AHORA = new Date("2026-11-11T20:00:00Z"); // 14:00 en la Ciudad de México

const VACIO: DatosInicio = {
  total_proyectos: 0,
  ultimo_analisis_en: null,
  hallazgos: { crítica: 0, alta: 0, media: 0, baja: 0 },
  proyectos: [],
  actividad: [],
};

const CON_DATOS: DatosInicio = {
  total_proyectos: 2,
  ultimo_analisis_en: "2026-11-11T19:48:00Z",
  hallazgos: { crítica: 3, alta: 7, media: 41, baja: 128 },
  proyectos: [
    {
      id: "p1",
      nombre: "Punto de venta",
      origen: null,
      ultimo_analisis: {
        id: "a1",
        creado_en: "2026-11-11T19:48:00Z",
        total: 63,
        por_severidad: { crítica: 2, alta: 5, media: 20, baja: 36 },
      },
    },
    { id: "p2", nombre: "Bot de inscripciones", origen: null, ultimo_analisis: null },
  ],
  actividad: [
    { tipo: "analisis", proyecto_id: "p1", proyecto: "Punto de venta", creado_en: "2026-11-11T19:48:00Z", total: 63 },
  ],
};

const CUOTA = { tipo: "lista" as const, cuota: { usadas: 4, limite: 20, restantes: 16 } };
const SERVICIO = { motor: "0.1.0", ia: { proveedor: "gemini", modelo: "gemini-3.5-flash-lite" }, entornoAislado: false };

function pintar(datos: DatosInicio) {
  return renderToStaticMarkup(<ContenidoInicio datos={datos} cuota={CUOTA} servicio={SERVICIO} ahora={AHORA} />);
}

describe("ContenidoInicio", () => {
  it("vacío: el Empty con «Crea tu primer proyecto» y el botón primario, sin tira ni proyectos", () => {
    const markup = pintar(VACIO);

    expect(markup).toContain("Crea tu primer proyecto");
    expect(markup).toMatch(/<a\b[^>]*data-variant="primario"[^>]*href="\/proyectos"[^>]*>[\s\S]*Nuevo proyecto/);
    expect(markup).not.toContain("Proyectos recientes");
    expect(markup).not.toContain("Hallazgos en tus proyectos");
    expect(markup).not.toContain("Actividad reciente");
    // La columna derecha sigue: cuota y estado del servicio.
    expect(markup).toContain("Consultas de IA hoy");
    expect(markup).toContain("Estado del servicio");
  });

  it("con datos: subtítulo, tira con los cuatro conteos y proyectos recientes", () => {
    const markup = pintar(CON_DATOS);

    expect(markup).toContain("2 proyectos · último análisis hace 12 min");
    expect(markup).toContain("Hallazgos en tus proyectos");
    expect(markup).toContain("del último análisis de cada proyecto");
    for (const n of [">3<", ">7<", ">41<", ">128<"]) expect(markup).toContain(n);
    expect(markup).toContain("Proyectos recientes");
    expect(markup).toContain("Analizado");
    expect(markup).toContain("Sin analizar");
  });

  it("acciones: «Ver hallazgos» si hay análisis, «Analizar» si no, y «Código» habilitado (S033-P5)", () => {
    const markup = pintar(CON_DATOS);

    expect(markup).toContain('href="/proyectos/p1/analisis"');
    expect(markup).toMatch(/<a\b[^>]*href="\/proyectos\/p2"[^>]*>Analizar<\/a>/);
    expect(markup).toMatch(/<a\b[^>]*href="\/proyectos\/p1\/codigo"[^>]*>Código<\/a>/);
    expect(markup).toMatch(/<a\b[^>]*href="\/proyectos\/p2\/codigo"[^>]*>Código<\/a>/);
    expect(markup).not.toMatch(/aria-disabled="true"[^>]*>Código</);
  });

  it("columna derecha: cuota del mismo dato que la barra y el aviso del entorno aislado", () => {
    const markup = pintar(CON_DATOS);

    expect(markup).toContain(">16<");
    expect(markup).toContain("de 20 disponibles");
    expect(markup).toContain("Una consulta que falla no se cuenta.");
    expect(markup).toContain("motor 0.1.0");
    expect(markup).toContain("gemini-3.5-flash-lite");
    expect(markup).toContain(
      "Las correcciones se proponen y se revisan; la ejecución aislada no está activa en esta versión (ADR-0003).",
    );
    expect(markup).not.toContain("Entorno aislado no disponible.");
    // Informativo y neutro: ya no es el aviso naranja de alarma.
    expect(markup).not.toContain("bg-aviso-suave");
  });

  it("accesos: «Cómo se usa» abre /ayuda y «Historial» no se muestra", () => {
    const markup = pintar(CON_DATOS);

    expect(markup).toMatch(/<a\b[^>]*href="\/ayuda"[^>]*>[\s\S]*Cómo se usa Sentinels/);
    expect(markup).not.toContain("Historial de análisis");
    expect(markup.toLowerCase()).not.toContain("próximamente");
    expect(markup).toContain('href="/proyectos/p1/reglas"');
  });

  it("actividad: solo análisis terminados, con su proyecto y conteo", () => {
    const markup = pintar(CON_DATOS);

    expect(markup).toContain("Análisis terminado");
    expect(markup).toContain("Punto de venta · 63 hallazgos");
    expect(markup).not.toContain("[IA]");
  });
});
