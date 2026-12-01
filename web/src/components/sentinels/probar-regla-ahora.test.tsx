import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ProbarReglaAhora } from "./probar-regla-ahora";

describe("ProbarReglaAhora (SP6-A18)", () => {
  const proyectoId = "proyecto-demo-123";

  it("renderiza la sección con el diseño exacto de Luis (Reglas-negocio.dc.html)", () => {
    const markup = renderToStaticMarkup(
      <ProbarReglaAhora proyectoId={proyectoId} cuotaRestantesInicial={15} />
    );

    expect(markup).toContain('aria-labelledby="t-probar"');
    expect(markup).toContain("[IA]");
    expect(markup).toContain("Probar una regla ahora");
    expect(markup).toContain("Regla a comprobar");
    // S042-P3 (T09.7): sin el límite real no se escribe «20» ni ningún otro número de respaldo.
    expect(markup).toContain("Usa 1 de tus consultas de IA del día · te quedan 15.");
    expect(markup).toContain("0 / 300");
    expect(markup).toContain("Probar regla");
  });

  it("con el límite real lo nombra junto a las que quedan", () => {
    const markup = renderToStaticMarkup(
      <ProbarReglaAhora proyectoId={proyectoId} cuotaRestantesInicial={3} cuotaLimiteInicial={7} />
    );
    expect(markup).toContain("Usa 1 de las 7 consultas de IA del día · te quedan 3.");
  });

  it("muestra la aclaración obligatoria de no guardado en el tablero", () => {
    const markup = renderToStaticMarkup(
      <ProbarReglaAhora proyectoId={proyectoId} cuotaRestantesInicial={10} />
    );

    expect(markup).toContain(
      "Lo que encuentre es una sugerencia: no se guarda como hallazgo ni cambia los conteos del tablero."
    );
  });

  it("el botón 'Probar regla' inicia deshabilitado cuando el campo está vacío", () => {
    const markup = renderToStaticMarkup(
      <ProbarReglaAhora proyectoId={proyectoId} cuotaRestantesInicial={20} />
    );

    expect(markup).toContain("disabled");
  });

  it("utiliza tokens semánticos de diseño y cero colores hex directos", () => {
    const markup = renderToStaticMarkup(
      <ProbarReglaAhora proyectoId={proyectoId} cuotaRestantesInicial={5} />
    );

    // Debe usar tokens de Tailwind del ADR-0008
    expect(markup).toContain("border-dashed");
    expect(markup).toContain("border-aviso");
    expect(markup).toContain("bg-superficie");

    // No debe contener colores hex crudos en clases ni atributos
    expect(markup).not.toMatch(/#[0-9a-fA-F]{3,6}/);
    expect(markup).not.toContain("dark:");
  });
});
