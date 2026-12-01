import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { BotonesAceptacionIa, EstadoAceptacionIa } from "./aceptacion-ia";

// S042-P3 (j). Los textos y qué botón queda deshabilitado están escritos a mano.
const sinAccion = () => undefined;
// El atributo, no la palabra: las clases del botón también dicen «disabled:…».
const DESHABILITADO = ' disabled=""';

function boton(html: string, id: string): string {
  return html.match(new RegExp(`<button[^>]*id="${id}"[^>]*>.*?</button>`, "s"))?.[0] ?? "";
}

function pintarBotones(props: Partial<React.ComponentProps<typeof BotonesAceptacionIa>>) {
  return renderToStaticMarkup(
    <BotonesAceptacionIa
      vigente={false}
      carga="lista"
      enCurso={null}
      onAceptar={sinAccion}
      onRevocar={sinAccion}
      {...props}
    />,
  );
}

describe("EstadoAceptacionIa", () => {
  it("mientras consulta lo dice como estado", () => {
    const html = renderToStaticMarkup(<EstadoAceptacionIa carga="cargando" onReintentar={sinAccion} />);
    expect(html).toContain("Consultando la aceptación de IA…");
    expect(html).toContain('role="status"');
  });

  it("si la consulta falla muestra el error y «Reintentar»", () => {
    const html = renderToStaticMarkup(<EstadoAceptacionIa carga="error" onReintentar={sinAccion} />);
    expect(html).toContain('role="alert"');
    expect(html).toContain(
      "No se pudo consultar si este proyecto tiene la aceptación de IA. Inténtalo de nuevo.",
    );
    expect(html).toContain("Reintentar");
  });

  it("con la aceptación ya leída no pinta nada", () => {
    expect(renderToStaticMarkup(<EstadoAceptacionIa carga="lista" onReintentar={sinAccion} />)).toBe("");
  });
});

describe("BotonesAceptacionIa", () => {
  it("sin aceptación: se puede aceptar y no revocar", () => {
    const html = pintarBotones({ vigente: false });
    expect(boton(html, "btn-aceptar-ia")).not.toContain(DESHABILITADO);
    expect(boton(html, "btn-revocar-ia")).toContain(DESHABILITADO);
  });

  it("con aceptación vigente: se puede revocar y no aceptar", () => {
    const html = pintarBotones({ vigente: true });
    expect(boton(html, "btn-aceptar-ia")).toContain(DESHABILITADO);
    expect(boton(html, "btn-revocar-ia")).not.toContain(DESHABILITADO);
  });

  it("mientras acepta dice «Aceptando…» y los dos quedan deshabilitados", () => {
    const html = pintarBotones({ vigente: false, enCurso: "aceptando" });
    expect(boton(html, "btn-aceptar-ia")).toContain("Aceptando…");
    expect(boton(html, "btn-aceptar-ia")).toContain('aria-busy="true"');
    expect(boton(html, "btn-aceptar-ia")).toContain(DESHABILITADO);
    expect(boton(html, "btn-revocar-ia")).toContain(DESHABILITADO);
  });

  it("mientras revoca dice «Revocando…» y los dos quedan deshabilitados", () => {
    const html = pintarBotones({ vigente: true, enCurso: "revocando" });
    expect(boton(html, "btn-revocar-ia")).toContain("Revocando…");
    expect(boton(html, "btn-revocar-ia")).toContain('aria-busy="true"');
    expect(boton(html, "btn-revocar-ia")).toContain(DESHABILITADO);
    expect(boton(html, "btn-aceptar-ia")).toContain(DESHABILITADO);
  });

  it("sin haber leído la aceptación (cargando o error) no se puede ni aceptar ni revocar", () => {
    for (const carga of ["cargando", "error"] as const) {
      const html = pintarBotones({ carga });
      expect(boton(html, "btn-aceptar-ia")).toContain(DESHABILITADO);
      expect(boton(html, "btn-revocar-ia")).toContain(DESHABILITADO);
    }
  });
});

describe("página de contexto y aceptación", () => {
  it("usa estos estados y ya no deja errores solo en la consola", async () => {
    const { readFileSync } = await import("node:fs");
    const fuente = readFileSync("src/app/proyectos/[id]/contexto/page.tsx", "utf8");
    expect(fuente).not.toContain("console.error");
    expect(fuente).toContain("<EstadoAceptacionIa");
    expect(fuente).toContain("<BotonesAceptacionIa");
  });
});
