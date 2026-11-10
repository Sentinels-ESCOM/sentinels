import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Dialog } from "@/components/ui/dialog";
import { AlternativasPanel } from "./propuesta-correccion";
import { PorQueFunciona } from "./por-que-funciona";
import { conservaYRompe, sinEntornoAislado, unaAlternativa } from "@/lib/__fixtures__/alternativas";
import type { RespuestaAlternativas } from "@/lib/alternativas";

// SP7-A17: los esperados están escritos a mano a partir de los datos de `conservaYRompe` y
// `sinEntornoAislado` (3 pruebas; la alternativa 2 rompe dos de ellas).

function textoVisible(markup: string) {
  return markup
    .replace(/<span class="sr-only">[^<]*<\/span>/g, "")
    .replace(/<[^>]*>/g, " ")
    .replace(/&quot;/g, '"')
    .replace(/\s+/g, " ")
    .trim();
}

function evidencia(respuesta: RespuestaAlternativas, indice = 0) {
  return renderToStaticMarkup(
    <PorQueFunciona alternativa={respuesta.alternativas[indice]} pruebas={respuesta.pruebas} />,
  );
}

function panel(respuesta: RespuestaAlternativas) {
  return renderToStaticMarkup(
    <Dialog open>
      <AlternativasPanel
        proyectoId="proyecto-demo-123"
        hallazgo={{
          id: "hallazgo-1",
          archivo: "ventas.py",
          linea: 12,
          regla: "sql-armado-execute",
          rf: "RF-14",
          severidad: "alta",
          mensaje: "Consulta SQL armada con texto.",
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

describe("PorQueFunciona · evidencia separada del modelo (SP7-A17.1)", () => {
  it("muestra la tarjeta de evidencia con sus dos partes", () => {
    const visible = textoVisible(evidencia(conservaYRompe));

    expect(visible).toContain("¿Por qué funciona?");
    expect(visible).toContain("Evidencia · lo comprobó Sentinels, no el modelo");
    expect(visible).toContain("1 · Revisión sin ejecutar");
    expect(visible).toContain("2 · Pruebas ejecutadas en el entorno aislado");
  });

  it("lista los tres criterios de la revisión sin ejecutar con su detalle", () => {
    const visible = textoVisible(evidencia(conservaYRompe));

    expect(visible).toContain("Se lee sin errores La propuesta conserva sintaxis válida.");
    expect(visible).toContain("La regla ya no salta El patrón señalado deja de aparecer.");
    expect(visible).toContain("No aparece nada nuevo No agrega otros hallazgos.");
  });

  it("no lleva ningún texto del modelo ni la marca [IA]", () => {
    const markup = evidencia(conservaYRompe);

    expect(markup).not.toContain("[IA]");
    expect(markup).not.toContain("sin validar");
    expect(markup).not.toContain("Normaliza la entrada antes de calcular el resultado.");
    expect(markup).not.toContain("Evita que el valor sin validar active el hallazgo.");
    expect(markup).not.toContain("Conserva el resultado para entradas válidas.");
  });

  it("en el panel la evidencia queda fuera del recuadro [IA] y va antes que él (orden de teléfono)", () => {
    const markup = panel(conservaYRompe);
    const evidenciaEn = markup.indexOf("¿Por qué funciona?");
    const iaEn = markup.indexOf('aria-label="Explicación de la IA"');
    const cambioEn = markup.indexOf("El cambio");

    expect(evidenciaEn).toBeGreaterThan(-1);
    expect(iaEn).toBeGreaterThan(-1);
    expect(cambioEn).toBeLessThan(evidenciaEn);
    expect(evidenciaEn).toBeLessThan(iaEn);
    expect(markup.slice(iaEn)).not.toContain("Evidencia");
  });
});

describe("PorQueFunciona · resultado de la validación (SP7-A17.2)", () => {
  it("conserva: franja, cifras de original y corrección, y las tres pruebas en verde", () => {
    const markup = evidencia(conservaYRompe, 0);
    const visible = textoVisible(markup);

    expect(visible).toContain("Conserva el comportamiento");
    expect(visible).toContain("3 de 3 pasan con el código original");
    expect(visible).toContain("3 de 3 pasan con la corrección");
    expect(visible).toContain("test_encuentra_por_parte_del_nombre");
    expect(visible).toContain("test_busqueda_sin_distinguir_mayusculas");
    expect(visible).toContain("test_resultados_ordenados_por_nombre");
    expect(markup).toContain("bg-exito-suave");
    expect(markup).not.toContain("(se rompe)");
  });

  it("rompe: dice cuántas, cuáles, y la cifra de la corrección en rojo", () => {
    const markup = evidencia(conservaYRompe, 1);
    const visible = textoVisible(markup);

    expect(visible).toContain("Rompe 2 pruebas");
    expect(visible).toContain("3 de 3 pasan con el código original");
    expect(visible).toContain("1 de 3 pasan con la corrección");
    expect(markup).toContain("bg-error-suave");
    expect(markup).toContain("test_busqueda_sin_distinguir_mayusculas<span class=\"sr-only\"> (se rompe)</span>");
    expect(markup).toContain("test_resultados_ordenados_por_nombre<span class=\"sr-only\"> (se rompe)</span>");
    expect(markup).toContain("test_encuentra_por_parte_del_nombre<span class=\"sr-only\"> (pasa)</span>");
  });

  it("dice de dónde salieron las pruebas", () => {
    expect(textoVisible(evidencia(conservaYRompe))).toContain(
      "Pruebas generadas por la IA: el proyecto no traía pruebas. Solo cuentan las que pasan con el código original.",
    );
  });

  it("el archivo de pruebas va en un bloque que se abre y se cierra, cerrado al inicio", () => {
    const markup = evidencia(conservaYRompe);

    expect(markup).toContain("<details");
    expect(markup).not.toContain("<details open");
    expect(textoVisible(markup)).toContain("Ver el archivo de pruebas (3 pruebas)");
    expect(markup).toContain('aria-label="Archivo de pruebas ejecutado en el entorno aislado"');
    expect(markup).toContain("def test_resultados_ordenados_por_nombre():");
  });

  it("si la API manda solo el nombre del archivo, se muestra el nombre sin bloque", () => {
    const markup = evidencia(unaAlternativa);

    expect(markup).not.toContain("<details");
    expect(textoVisible(markup)).toContain("Archivo de pruebas: pruebas_generadas.py");
  });
});

describe("PorQueFunciona · sin entorno aislado (SP7-A17.3)", () => {
  it("dice que no se pudo validar y por qué", () => {
    const visible = textoVisible(evidencia(sinEntornoAislado));

    expect(visible).toContain("No se pudo validar");
    expect(visible).toContain(
      "El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo.",
    );
  });

  it("no muestra ningún número de pruebas ni el archivo", () => {
    const partePruebas = textoVisible(evidencia(sinEntornoAislado)).split("2 · Pruebas ejecutadas en el entorno aislado")[1].trim();

    expect(partePruebas).toBe(
      "No se pudo validar El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo.",
    );
    expect(partePruebas).not.toMatch(/\d/);
  });

  it("aunque la API mande cifras, con «no se pudo validar» no se muestran", () => {
    const conCifras: RespuestaAlternativas = {
      ...conservaYRompe,
      alternativas: [
        {
          ...conservaYRompe.alternativas[0],
          validacion: {
            estado: "no se pudo validar",
            pasan_original: 3,
            pasan_corregido: 0,
            total: 3,
            rotas: [],
            motivo: "tiempo agotado al ejecutar pruebas en entorno aislado",
          },
        },
      ],
    };
    const partePruebas = textoVisible(evidencia(conCifras)).split("2 · Pruebas ejecutadas en el entorno aislado")[1].trim();

    expect(partePruebas).toBe(
      "No se pudo validar Tiempo agotado al ejecutar pruebas en entorno aislado. La revisión sin ejecutar sí se hizo.",
    );
  });
});
