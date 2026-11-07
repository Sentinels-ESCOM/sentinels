import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Dialog } from "@/components/ui/dialog";
import { AlternativasPanel, type EstadoPanel } from "./propuesta-correccion";
import { ErrorApi } from "@/lib/api";
import {
  ningunaRecomendable,
  dosAlternativas,
  tresAlternativas,
  unaAlternativa,
} from "@/lib/__fixtures__/alternativas";
import {
  parsearAlternativas,
  resultadoErrorAlternativas,
  type RespuestaAlternativas,
} from "@/lib/alternativas";

const proyectoId = "proyecto-demo-123";
const hallazgo = {
  id: "hallazgo-1",
  archivo: "src/ejemplo.py",
  linea: 12,
  regla: "regla-ejemplo",
  rf: "RF-01",
  severidad: "media" as const,
  mensaje: "La entrada debe normalizarse antes de usarla.",
  instrumento: { nombre: "regla propia" as const, version: "1.0" },
  estado: "detectado por regla" as const,
  version_motor: "motor-1",
};

function estadoExitoso(respuesta: RespuestaAlternativas): EstadoPanel {
  return { tipo: "exito", respuesta };
}

function textoVisible(markup: string) {
  return markup.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
}

function renderPanel(props: React.ComponentProps<typeof AlternativasPanel>) {
  return renderToStaticMarkup(
    <Dialog open>
      <AlternativasPanel {...props} />
    </Dialog>,
  );
}

function renderRespuesta(respuesta: RespuestaAlternativas, activa = respuesta.alternativas[0].id) {
  return renderPanel({
    proyectoId,
    hallazgo,
    estado: estadoExitoso(respuesta),
    activa,
    onActivaChange: () => undefined,
    reintentar: () => undefined,
  });
}

function renderError(error: unknown) {
  const resultado = resultadoErrorAlternativas(error);
  return renderPanel({
    proyectoId,
    hallazgo,
    estado: { tipo: "error", error: resultado },
    activa: null,
    onActivaChange: () => undefined,
    reintentar: () => undefined,
  });
}

describe("AlternativasDialog (SP7-A19.1)", () => {
  it("muestra una alternativa, su razón, modelo, versión y estado sin validar sin tabla", () => {
    const markup = renderRespuesta(unaAlternativa);

    expect(markup).toContain("Correcciones propuestas");
    expect(markup).toContain("La IA propuso 1 alternativa");
    expect(markup).toContain("Por qué hay una sola");
    expect(markup).toContain(unaAlternativa.razon_una_sola);
    expect(markup).toContain("[IA]");
    expect(markup).toContain("sin validar");
    const visible = textoVisible(markup);
    expect(visible).toContain("Modelo: proveedor-simulado");
    expect(visible).toContain("Versión: s7-fixture-1");
    expect(markup).not.toContain("Comparación de alternativas de corrección");
    expect(markup).toContain("Las propuestas solo se muestran; no se aplican a tu proyecto.");
    expect(markup).toContain("★ Recomendada");
  });

  it("muestra dos alternativas y la marca recomendada solo en la alternativa enviada por la API", () => {
    const markup = renderRespuesta(dosAlternativas);

    expect(markup).toContain("La IA propuso 2 alternativas");
    expect(markup).toContain("Comparación de alternativas de corrección");
    expect(markup).toContain("alt-1");
    expect(markup).toContain("alt-2");
    expect(markup).toContain("★ Recomendada");
    expect(markup).toContain("Qué cambia");
    expect(markup).toContain("Por qué resuelve");
    expect(markup).toContain("Qué conserva");
    expect(markup).toContain("La recomendada es la que cumple la revisión y conserva el comportamiento; si varias lo hacen, la que cambia menos líneas. No la elige el modelo.");
  });

  it("muestra tres alternativas con sus pestañas, diff y explicación de IA", () => {
    const markup = renderRespuesta(tresAlternativas);

    expect(markup).toContain("La IA propuso 3 alternativas");
    expect(markup).toContain("alt-1");
    expect(markup).toContain("alt-2");
    expect(markup).toContain("alt-3");
    expect(markup).toContain("Diff de alt-1; no se aplica al proyecto");
    expect(markup).toContain("Versión: s7-fixture-1");
    expect(markup).toContain("★ Recomendada");

    const markupAlt2 = renderRespuesta(tresAlternativas, "alt-2");
    expect(markupAlt2).toContain("Separa la normalización en una instrucción previa.");
    expect(markupAlt2).toContain("Hace explícita la operación que evita el hallazgo.");
    expect(markupAlt2).toContain("Mantiene el mismo valor final para entradas válidas.");

    const markupAlt3 = renderRespuesta(tresAlternativas, "alt-3");
    expect(markupAlt3).toContain("Usa una función auxiliar para validar y normalizar la entrada.");
    expect(markupAlt3).toContain("Centraliza la comprobación que requiere la regla.");
    expect(markupAlt3).toContain("Conserva la salida normalizada del flujo principal.");
  });

  it("avisa cuando ninguna alternativa viene marcada como recomendable", () => {
    const markup = renderRespuesta(ningunaRecomendable);

    expect(markup).toContain("Ninguna alternativa conserva el comportamiento");
    expect(markup).toContain("Las 2 alternativas rompen al menos una prueba. Revisa los cambios con cuidado o corrige el hallazgo a mano.");
    expect(markup).not.toContain("★ Recomendada");
  });

  it("muestra una sola alternativa sin recomendada como lo hace hoy y deja visible el caso ambiguo", () => {
    const unaSinRecomendar: RespuestaAlternativas = {
      ...unaAlternativa,
      alternativas: [{ ...unaAlternativa.alternativas[0], recomendada: false }],
    };
    const markup = renderRespuesta(unaSinRecomendar);

    expect(markup).toContain("Por qué hay una sola");
    expect(markup).toContain(unaAlternativa.razon_una_sola);
    expect(markup).not.toContain("Comparación de alternativas de corrección");
    expect(markup).not.toContain("★ Recomendada");
    expect(markup).toContain("Ninguna alternativa conserva el comportamiento");
  });

  it.each([
    [403, "Falta aceptar el envío a la IA", "Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.", "Revisar y aceptar"],
    [429, "Ya usaste tus consultas de hoy", "Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.", undefined],
    [503, "El servicio de IA no respondió", "El proveedor del modelo no contestó. Inténtalo de nuevo en unos minutos; lo que detectó el motor sigue disponible.", "Reintentar"],
  ] as const)("muestra el estado HTTP %s dentro del diálogo", (status, titulo, texto, boton) => {
    const markup = renderError(new ErrorApi(`La API respondió con el estado ${status}.`, status));

    expect(markup).toContain(titulo);
    expect(markup).toContain(texto);
    if (boton) expect(markup).toContain(boton);
  });

  it("muestra el estado claro de API apagada sin inventar datos", () => {
    const markup = renderError(new Error("API apagada"));

    expect(markup).toContain("No se pudo conectar con la API");
    expect(markup).toContain("API apagada");
    expect(markup).toContain("Reintentar");
    expect(markup).not.toContain("proveedor-simulado");
  });
});

describe("parsearAlternativas (SP7-A19.1)", () => {
  it.each([
    ["campos obligatorios faltantes", { ...unaAlternativa, modelo: "" }],
    ["más de tres alternativas", { ...tresAlternativas, alternativas: [...tresAlternativas.alternativas, { ...unaAlternativa.alternativas[0], id: "alt-4", recomendada: false }] }],
    ["IDs repetidos", { ...dosAlternativas, alternativas: [{ ...dosAlternativas.alternativas[0], id: "mismo-id" }, { ...dosAlternativas.alternativas[1], id: "mismo-id" }] }],
    ["más de una recomendada", { ...dosAlternativas, alternativas: dosAlternativas.alternativas.map((alternativa) => ({ ...alternativa, recomendada: true })) }],
  ] as const)("rechaza %s", (_caso, invalida) => {
    expect(parsearAlternativas(invalida)).toBeNull();
  });

  it("acepta las fixtures v0.7 válidas reutilizadas por la vista", () => {
    expect(parsearAlternativas(unaAlternativa)).not.toBeNull();
    expect(parsearAlternativas(dosAlternativas)).not.toBeNull();
    expect(parsearAlternativas(tresAlternativas)).not.toBeNull();
    expect(parsearAlternativas(ningunaRecomendable)).not.toBeNull();
  });
});
