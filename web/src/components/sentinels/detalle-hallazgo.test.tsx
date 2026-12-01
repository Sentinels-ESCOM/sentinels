import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { DetalleHallazgo } from "./detalle-hallazgo";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

// S042-P3 (k): tras #378 hay hallazgos que no son de un archivo .py (dependencias vulnerables en
// requirements.txt). Los esperados están escritos a mano.
const DE_PYTHON: Hallazgo = {
  id: "h-1",
  archivo: "app/pagos.py",
  linea: 12,
  regla: "regla propia sql-armado-execute",
  rf: "RF-14",
  severidad: "alta",
  mensaje: "La consulta se arma con texto del usuario.",
  instrumento: { nombre: "regla propia", version: "0.1.0" },
  estado: "detectado por regla",
  version_motor: "0.1.0",
};

const DE_DEPENDENCIAS: Hallazgo = {
  ...DE_PYTHON,
  id: "h-2",
  archivo: "requirements.txt",
  linea: 1,
  regla: "regla propia dependencia-vulnerable",
  rf: "RF-17",
  severidad: "crítica",
  mensaje: "Dependencia vulnerable PyYAML==5.3",
};

const pintar = (hallazgo: Hallazgo) =>
  renderToStaticMarkup(<DetalleHallazgo proyectoId="p-1" hallazgo={hallazgo} />);

describe("DetalleHallazgo", () => {
  it("muestra el nombre del tipo junto a su código", () => {
    expect(pintar(DE_PYTHON)).toContain("<dd>RF-14 Inyección SQL</dd>");
    expect(pintar(DE_DEPENDENCIAS)).toContain("<dd>RF-17 Dependencias vulnerables</dd>");
  });

  it("en un archivo .py ofrece «Proponer alternativas»", () => {
    const html = pintar(DE_PYTHON);
    expect(html).toContain("Proponer alternativas");
    expect(html).not.toContain("solo se proponen para archivos de Python");
  });

  it("en requirements.txt no ofrece alternativas y dice por qué", () => {
    const html = pintar(DE_DEPENDENCIAS);
    expect(html).not.toContain("Proponer alternativas");
    expect(html).toContain("Las alternativas con IA solo se proponen para archivos de Python (.py).");
    expect(html).toContain("<code>requirements.txt</code>");
  });
});
