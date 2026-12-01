import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { FiltrosTablero } from "@/components/sentinels/filtros-tablero";
import { hallazgosCorpusOptimizacion as CORPUS } from "@/lib/__fixtures__/corpus-optimizacion";
import {
  contarPorSeveridad,
  FILTROS_TABLERO_VACIOS,
  filtrarHallazgos,
  ordenarPorSeveridad,
} from "@/lib/tablero";
import type { Hallazgo } from "@/lib/tipos-hallazgo";
import { contarPorTipo } from "@/lib/tipos-problema";

// SP8-A17.2 · AC-S7-10 (Francisco, santiago-illoldi-aceptacion-s7.md): con el corpus de
// optimización de Mariana, el tipo «Optimización» dice 4 en la tira, la lista filtrada tiene 4
// renglones (uno por archivo de patrón) y el archivo limpio no tiene ninguno. Esperados a mano,
// de esperados.json de Mariana (líneas 7, 6, 7 y 7).

const ESPERADOS_OPTIMIZACION = [
  ["rf18_append_bucle.py", 7],
  ["rf18_concatenacion_bucle.py", 7],
  ["rf18_in_lista_bucle.py", 7],
  ["rf18_range_len.py", 6],
];

function textoVisible(markup: string) {
  return markup.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
}

function tablero(hallazgos: Hallazgo[]) {
  // La tira usa la lista filtrada; los conteos completos conservan la aserción RF-25.
  const ordenados = ordenarPorSeveridad(hallazgos);
  const visibles = filtrarHallazgos(ordenados, [], "optimizacion");
  const conteosTipo = contarPorTipo(ordenados);
  const conteosTipoVisibles = contarPorTipo(visibles);
  const markup = renderToStaticMarkup(
    <FiltrosTablero
      conteos={contarPorSeveridad(visibles)}
      conteosTipo={conteosTipoVisibles}
      total={ordenados.length}
      totalFiltrado={visibles.length}
      mostrando={visibles.length}
      filtros={{ ...FILTROS_TABLERO_VACIOS, eje: "optimizacion" }}
      opcionesArchivos={[...new Set(hallazgos.map((hallazgo) => hallazgo.archivo))]}
      opcionesReglas={[...new Set(hallazgos.map((hallazgo) => hallazgo.regla))]}
      busqueda=""
      orden="severidad"
      onCambio={() => undefined}
      onBusqueda={() => undefined}
      onOrden={() => undefined}
      onQuitarFiltros={() => undefined}
      mostrarBotonQuitar={visibles.length > 0}
    />,
  );
  return { visibles, conteosTipo, texto: textoVisible(markup) };
}

describe("AC-S7-10 · conteos de «Optimización» con el corpus de Mariana", () => {
  it("la tira de tipos dice 4 Optimización y la lista filtrada tiene 4 renglones", () => {
    const { visibles, conteosTipo, texto } = tablero(CORPUS);

    expect(conteosTipo.find((c) => c.tipo === "optimizacion")?.total).toBe(4);
    expect(visibles).toHaveLength(4);
    expect(texto).toContain("4 Optimización");
    expect(texto).toContain("Mostrando 4 de 14");
  });

  it("un renglón por archivo de patrón, en la línea que escribió Mariana", () => {
    const { visibles } = tablero(CORPUS);
    const renglones = visibles.map((h) => [h.archivo, h.linea]).sort();

    expect(renglones).toEqual(ESPERADOS_OPTIMIZACION);
  });

  it("el archivo limpio da 0 de optimización", () => {
    const { visibles } = tablero(CORPUS);

    expect(visibles.filter((h) => h.archivo === "limpio.py")).toHaveLength(0);
  });

  it("con `eje` de la API (v0.7) el resultado es el mismo", () => {
    const conEje = CORPUS.map((h) => (h.rf === "RF-18" ? { ...h, eje: "optimizacion" as const } : h));
    const { visibles, texto } = tablero(conEje);

    expect(visibles).toHaveLength(4);
    expect(texto).toContain("4 Optimización");
  });

  it("los tres tipos suman la lista completa (RF-25)", () => {
    const { conteosTipo } = tablero(CORPUS);

    expect(conteosTipo.reduce((suma, c) => suma + c.total, 0)).toBe(14);
  });
});
