import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiFetch } from "@/lib/api";
import { probarReglaEnProyecto, TITULO_RESPUESTA_NO_USABLE } from "@/lib/reglas-probar";
import { ANCLA_EDITOR_CONTEXTO, rutaEditorDeContexto } from "@/lib/ruta-contexto";
import { EnlaceEditarContexto, TarjetaErrorRegla } from "./probar-regla-ahora";

// S043-P8 (ensayo con IA real, 2-dic): la tarjeta de error pintaba el código crudo «ia_no_responde» y su
// título («no respondió») contradecía el cuerpo («devolvió una respuesta que no se pudo validar»); y
// «Editar contexto» llevaba a /contexto (procesar) en vez de al editor del texto.

vi.mock("@/lib/api", () => ({ apiFetch: vi.fn() }));

const MENSAJE_NO_VALIDADA =
  "La IA devolvió una respuesta que no se pudo validar y se descartó; los hallazgos del análisis no cambian.";

function respuesta503(mensaje: string) {
  return new Response(JSON.stringify({ codigo: "ia_no_responde", mensaje }), { status: 503 });
}

describe("tarjeta de error de «Probar una regla»", () => {
  beforeEach(() => vi.mocked(apiFetch).mockReset());

  it("NO muestra el código crudo (ia_no_responde) en el texto visible; va en data-codigo", () => {
    const marcado = renderToStaticMarkup(
      <TarjetaErrorRegla
        estado={{
          tipo: "error",
          codigo: "ia_no_responde",
          titulo: TITULO_RESPUESTA_NO_USABLE,
          texto: MENSAJE_NO_VALIDADA,
          es403: false,
        }}
        proyectoId="p1"
        onReintentar={() => undefined}
      />,
    );

    const visible = marcado.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ");
    expect(visible).not.toContain("ia_no_responde");
    expect(visible).toContain(TITULO_RESPUESTA_NO_USABLE);
    expect(visible).toContain("no se pudo validar");
    expect(marcado).toContain('data-codigo="ia_no_responde"');
    expect(marcado).toContain('role="alert"');
  });

  it("un 503 de «respuesta no se pudo validar» no titula «no respondió» (el título no contradice al cuerpo)", async () => {
    vi.mocked(apiFetch).mockResolvedValue(respuesta503(MENSAJE_NO_VALIDADA));

    const res = await probarReglaEnProyecto("p1", "Ningún cobro menor a 10 pesos");

    expect(res.ok).toBe(false);
    if (!res.ok) {
      expect(res.titulo).toBe("La IA contestó algo que no se pudo usar");
      expect(res.titulo).not.toContain("no respondió");
      expect(res.texto).toBe(MENSAJE_NO_VALIDADA);
      expect(res.codigo).toBe("ia_no_responde"); // el código se conserva para soporte
    }
  });

  it("un 503 de proveedor caído sigue titulando «El servicio de IA no respondió»", async () => {
    vi.mocked(apiFetch).mockResolvedValue(
      respuesta503("El servicio externo no respondió; lo demás sigue funcionando."),
    );

    const res = await probarReglaEnProyecto("p1", "Una regla cualquiera");

    expect(res.ok).toBe(false);
    if (!res.ok) expect(res.titulo).toBe("El servicio de IA no respondió");
  });
});

describe("«Editar contexto» lleva al editor", () => {
  it("la ruta es /proyectos/<id>#contexto-de-negocio, no /contexto", () => {
    expect(ANCLA_EDITOR_CONTEXTO).toBe("contexto-de-negocio");
    expect(rutaEditorDeContexto("p-1")).toBe("/proyectos/p-1#contexto-de-negocio");
    expect(rutaEditorDeContexto("a b")).toBe("/proyectos/a%20b#contexto-de-negocio");
  });

  it("el enlace «Editar contexto» de la tarjeta de resultado usa el href nuevo", () => {
    const marcado = renderToStaticMarkup(<EnlaceEditarContexto proyectoId="p-1" />);

    expect(marcado).toContain('href="/proyectos/p-1#contexto-de-negocio"');
    expect(marcado).not.toContain("/contexto?");
    expect(marcado).not.toContain('href="/proyectos/p-1/contexto"');
    expect(marcado).toContain("«Editar contexto»");
  });
});
