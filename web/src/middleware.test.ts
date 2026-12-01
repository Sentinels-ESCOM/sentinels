import { beforeEach, describe, expect, it, vi } from "vitest";
import { NextRequest } from "next/server";

type CookieAEscribir = { name: string; value: string; options?: Record<string, unknown> };
type OpcionesCookies = {
  cookies: {
    getAll: () => unknown[];
    setAll: (cookies: CookieAEscribir[]) => void;
  };
};

const mockUser = vi.hoisted(() => ({
  actual: null as { id: string; email: string } | null,
}));

vi.mock("@supabase/ssr", () => ({
  createServerClient: (_url: string, _key: string, opciones: OpcionesCookies) => {
    return {
      auth: {
        getUser: vi.fn(async () => {
          // Si hay usuario simulado, simular refresco de cookies en setAll
          if (mockUser.actual) {
            opciones.cookies.setAll([
              { name: "sb-access-token", value: "token-renovado-123", options: { path: "/" } },
            ]);
            return { data: { user: mockUser.actual } };
          }
          return { data: { user: null } };
        }),
      },
    };
  },
}));

vi.mock("@/lib/supabase/config", () => ({
  getSupabasePublicConfig: () => ({
    url: "https://ejemplo.supabase.co",
    anonKey: "llave-anon-falsa",
  }),
}));

import { middleware, config } from "./middleware";

describe("middleware (SP10-A17.2, PA-036.6)", () => {
  beforeEach(() => {
    mockUser.actual = null;
  });

  it("config.matcher incluye la portada '/' para procesar el refresco de sesión", () => {
    expect(config.matcher).toContain("/");
  });

  it("permite el acceso anónimo a la portada '/' sin redirigir a /entrar", async () => {
    const req = new NextRequest("http://localhost:3000/");
    const res = await middleware(req);

    expect(res.status).toBe(200);
    expect(res.headers.get("location")).toBeNull();
  });

  it("redirige a /entrar en rutas protegidas cuando no hay sesión", async () => {
    const req = new NextRequest("http://localhost:3000/inicio");
    const res = await middleware(req);

    expect(res.status).toBe(307);
    expect(res.headers.get("location")).toBe("http://localhost:3000/entrar");
  });

  it("en la portada ('/'), guarda la sesión renovada en cookies y redirige a /inicio sin perderla al recargar (PA-036.6)", async () => {
    mockUser.actual = { id: "user-123", email: "test@ejemplo.com" };

    const req = new NextRequest("http://localhost:3000/");
    const res = await middleware(req);

    // Redirige a /inicio
    expect(res.status).toBe(307);
    expect(res.headers.get("location")).toBe("http://localhost:3000/inicio");

    // Verifica que la cookie renovada se guardó en la respuesta
    const cookieHeader = res.headers.get("set-cookie") || "";
    expect(cookieHeader).toContain("sb-access-token=token-renovado-123");
  });

  it("permite el paso a rutas protegidas cuando hay usuario autenticado", async () => {
    mockUser.actual = { id: "user-123", email: "test@ejemplo.com" };

    const req = new NextRequest("http://localhost:3000/inicio");
    const res = await middleware(req);

    expect(res.status).toBe(200);
    expect(res.headers.get("location")).toBeNull();
  });
});

// S042-P3: /admin exige sesión desde el servidor, igual que las demás pantallas con sesión.
describe("middleware: rutas que exigen sesión", () => {
  it("el matcher es exactamente esta lista, con /admin", () => {
    expect(config.matcher).toEqual([
      "/",
      "/inicio/:path*",
      "/proyectos/:path*",
      "/ajustes/:path*",
      "/admin/:path*",
      "/github/:path*",
    ]);
  });

  it("sin sesión, /admin redirige a /entrar", async () => {
    mockUser.actual = null;
    const res = await middleware(new NextRequest("http://localhost:3000/admin"));
    expect(res.status).toBe(307);
    expect(res.headers.get("location")).toBe("http://localhost:3000/entrar");
  });
});
