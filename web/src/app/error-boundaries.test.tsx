import React, {
  Children,
  isValidElement,
  type ReactElement,
  type ReactNode,
} from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import ErrorBoundary from "./error";
import GlobalErrorBoundary from "./global-error";
import { PantallaError } from "@/components/sentinels/pantalla-error";
import { Button } from "@/components/ui/button";

// Vitest eleva este mock antes de cargar global-error.tsx y su CSS global.
vi.mock("./globals.css", () => ({}));

type PropsBuscables = {
  children?: ReactNode;
  reset?: () => void;
  onClick?: () => void;
};

function encontrarElemento(
  contenido: ReactNode,
  tipo: React.ElementType,
): ReactElement<PropsBuscables> | undefined {
  for (const hijo of Children.toArray(contenido)) {
    if (!isValidElement<PropsBuscables>(hijo)) continue;
    if (hijo.type === tipo) return hijo;

    const encontrado = encontrarElemento(hijo.props.children, tipo);
    if (encontrado) return encontrado;
  }
}

function comprobarReintento(pagina: ReactNode, reset: () => void) {
  const pantalla = encontrarElemento(pagina, PantallaError);
  expect(pantalla?.props.reset).toBe(reset);

  const boton = encontrarElemento(PantallaError({ reset }), Button);
  expect(boton?.props.children).toBe("Reintentar");
  boton?.props.onClick?.();
  expect(reset).toHaveBeenCalledOnce();
}

describe("error.tsx", () => {
  it("muestra un mensaje seguro, regreso y reintento", () => {
    const reset = vi.fn();
    const pagina = ErrorBoundary({
      error: new Error("Traza interna que no debe mostrarse"),
      reset,
    });
    const markup = renderToStaticMarkup(pagina);

    expect(markup).toContain("No se pudo cargar esta página");
    expect(markup).toContain("Reintentar");
    expect(markup).toContain('href="/proyectos"');
    expect(markup).not.toContain("Traza interna que no debe mostrarse");
    comprobarReintento(pagina, reset);
  });
});

describe("global-error.tsx", () => {
  it("incluye html y body y no expone el error crudo", () => {
    const reset = vi.fn();
    const pagina = GlobalErrorBoundary({
      error: new Error("Traza global que no debe mostrarse"),
      reset,
    });
    const markup = renderToStaticMarkup(pagina);

    expect(markup).toContain("<html");
    expect(markup).toContain("<body");
    expect(markup).toContain("No se pudo cargar esta página");
    expect(markup).toContain("Reintentar");
    expect(markup).toContain('href="/proyectos"');
    expect(markup).not.toContain("Traza global que no debe mostrarse");
    comprobarReintento(pagina, reset);
  });
});
