import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Dialog } from "@/components/ui/dialog";
import { AlternativasPanel } from "@/components/sentinels/propuesta-correccion";
import { PorQueFunciona } from "@/components/sentinels/por-que-funciona";
import { dosAlternativas } from "@/lib/__fixtures__/alternativas";
import {
  optimizacionConTiempos,
  tiemposMasLenta,
  tiemposMejora,
  tiemposSinEntorno,
  tiemposSinEntrada,
} from "@/lib/__fixtures__/tiempos";
import type { RespuestaAlternativas } from "@/lib/alternativas";
import type { TiemposAlternativa } from "@/lib/tiempos";

// SP8-A15.1 y A15.2: los cuatro casos del diseño (sp08 §4) con la API simulada (contrato v0.8).
// Esperados escritos a mano a partir de la imagen del diseño.

function textoVisible(markup: string) {
  return markup.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
}

function porQueFunciona(tiempos: TiemposAlternativa | null) {
  const alternativa = { ...dosAlternativas.alternativas[0], tiempos };
  return renderToStaticMarkup(<PorQueFunciona alternativa={alternativa} pruebas={dosAlternativas.pruebas} />);
}

function seccionTiempos(markup: string) {
  const inicio = markup.indexOf('aria-label="Tiempos antes y después"');
  return inicio < 0 ? "" : textoVisible(markup.slice(inicio));
}

function panel(respuesta: RespuestaAlternativas) {
  return renderToStaticMarkup(
    <Dialog open>
      <AlternativasPanel
        proyectoId="proyecto-demo-123"
        hallazgo={{
          id: "h-opt",
          archivo: "rf18_in_lista_bucle.py",
          linea: 7,
          regla: "in-lista-en-bucle",
          rf: "RF-18",
          severidad: "baja",
          mensaje: "Búsqueda con in sobre una lista dentro de un bucle.",
          instrumento: { nombre: "regla propia", version: "1.0" },
          estado: "detectado por regla",
          version_motor: "motor-1",
        }}
        estado={{ tipo: "exito", respuesta }}
        activa={respuesta.alternativas[0].id}
        onActivaChange={() => undefined}
        reintentar={() => undefined}
      />
    </Dialog>,
  );
}

describe("Tiempos en «¿Por qué funciona?» (SP8-A15)", () => {
  it("medido con mejora: original, optimizado, mejora en % y corridas", () => {
    const texto = seccionTiempos(porQueFunciona(tiemposMejora));

    expect(texto).toContain("Tiempos · los midió Sentinels en el entorno aislado, no el modelo");
    expect(texto).toContain("75 % menos tiempo");
    expect(texto).toContain("3.1 ms contra 12.4 ms");
    expect(texto).toContain("Original 12.4 ms");
    expect(texto).toContain("Esta alternativa 3.1 ms");
    expect(texto).toContain("Mediana de 15 corridas con la misma entrada. Medido en el entorno aislado.");
  });

  it("medido y más lenta: se muestra igual, en aviso", () => {
    const markup = porQueFunciona(tiemposMasLenta);
    const texto = seccionTiempos(markup);

    expect(texto).toContain("No es más rápida: 18 % más lenta");
    expect(texto).toContain("Original 12.4 ms");
    expect(texto).toContain("Esta alternativa 14.6 ms");
    expect(texto).toContain("Mediana de 15 corridas");
    expect(markup).toContain("bg-aviso-suave");
    expect(markup).toContain("bg-aviso");
  });

  it.each([
    ["sin entrada fija", tiemposSinEntrada, "No hay una entrada fija para medir esta función."],
    ["sin entorno aislado", tiemposSinEntorno, "El entorno aislado no está disponible."],
  ])("no medido %s: su razón y ningún número", (_caso, tiempos, motivo) => {
    const markup = porQueFunciona(tiempos);
    const texto = seccionTiempos(markup);

    expect(texto).toContain(`No medido ${motivo}`);
    // Ni cifras, ni «0 ms», ni «—», ni barras, ni corridas.
    expect(texto).not.toMatch(/\d/);
    expect(texto).not.toContain("ms");
    expect(texto).not.toContain("—");
    expect(texto).not.toContain("Mediana");
    expect(markup).not.toContain("rounded-full");
  });

  it("sin `tiempos` (no es de optimización) no hay tarjeta", () => {
    expect(porQueFunciona(null)).not.toContain("Tiempos antes y después");
  });
});

describe("Columna «Tiempo» en la comparación (SP8-A15)", () => {
  it("con tiempos: la columna con «75 % menos» y «No medido»", () => {
    const markup = panel(optimizacionConTiempos);
    const filas = [...markup.matchAll(/<tr\b[^>]*>[\s\S]*?<\/tr>/g)].map(([fila]) => textoVisible(fila));

    expect(filas[0]).toContain("Tiempo");
    expect(filas.some((fila) => fila.includes("75 % menos"))).toBe(true);
    expect(filas.some((fila) => fila.includes("No medido"))).toBe(true);
  });

  it("sin tiempos (otros ejes): la tabla sigue igual, sin columna «Tiempo»", () => {
    const markup = panel(dosAlternativas);
    const encabezado = textoVisible(markup.match(/<thead\b[\s\S]*?<\/thead>/)?.[0] ?? "");

    expect(encabezado).not.toContain("Tiempo");
    expect(encabezado).toContain("Pruebas ejecutadas");
  });
});
