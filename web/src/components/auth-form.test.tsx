import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: vi.fn(), refresh: vi.fn() }),
}));

import { AuthForm } from "./auth-form";

// S042-P3 (T02.5): /entrar?motivo=sesion-vencida le pasa este aviso al formulario.
describe("AuthForm: aviso de sesión vencida", () => {
  it("muestra el aviso sobre el formulario, como estado y no como error", () => {
    const html = renderToStaticMarkup(
      <AuthForm mode="login" initialAviso="Tu sesión venció; inicia sesión de nuevo." />,
    );
    expect(html).toContain("Tu sesión venció; inicia sesión de nuevo.");
    const aviso = html.match(/<div[^>]*role="status"[^>]*>/)?.[0] ?? "";
    expect(aviso).toContain("bg-aviso-suave");
    expect(html).not.toContain('role="alert"');
  });

  it("sin aviso el formulario queda como siempre", () => {
    const html = renderToStaticMarkup(<AuthForm mode="login" />);
    expect(html).toContain("Entra para continuar a tus proyectos.");
    expect(html).not.toContain("Tu sesión venció");
    expect(html).not.toContain('role="status"');
  });
});
