import { beforeEach, describe, expect, it, vi } from "vitest";

// Mismo texto que dio producción (Vercel, 19-nov 20:18) al refrescar la sesión desde la portada.
const ERROR_NEXT = "Cookies can only be modified in a Server Action or Route Handler.";

type CookieAEscribir = { name: string; value: string; options?: Record<string, unknown> };
type OpcionesCookies = {
  cookies: {
    getAll: () => unknown;
    setAll: (cookies: CookieAEscribir[]) => void;
  };
};

const estado = vi.hoisted(() => ({
  set: vi.fn(),
  getAll: vi.fn(() => [{ name: "sb-token", value: "viejo" }]),
  opciones: undefined as OpcionesCookies | undefined,
}));

vi.mock("next/headers", () => ({
  cookies: async () => ({ getAll: estado.getAll, set: estado.set }),
}));

vi.mock("@supabase/ssr", () => ({
  createServerClient: (_url: string, _key: string, opciones: OpcionesCookies) => {
    estado.opciones = opciones;
    return {};
  },
}));

vi.mock("./config", () => ({
  getSupabasePublicConfig: () => ({ url: "https://ejemplo.supabase.co", anonKey: "llave-falsa" }),
}));

import { createSupabaseServerClient } from "./server";

const COOKIES_NUEVAS: CookieAEscribir[] = [
  { name: "sb-token", value: "nuevo", options: { path: "/" } },
  { name: "sb-token.1", value: "resto", options: { path: "/" } },
];

describe("createSupabaseServerClient", () => {
  beforeEach(() => {
    estado.set.mockReset();
    estado.opciones = undefined;
  });

  it("lee las cookies de la petición", async () => {
    await createSupabaseServerClient();
    expect(estado.opciones?.cookies.getAll()).toEqual([{ name: "sb-token", value: "viejo" }]);
  });

  it("escribe las cookies cuando Next.js lo permite (Route Handler)", async () => {
    await createSupabaseServerClient();
    estado.opciones?.cookies.setAll(COOKIES_NUEVAS);
    expect(estado.set).toHaveBeenCalledTimes(2);
    expect(estado.set).toHaveBeenCalledWith("sb-token", "nuevo", { path: "/" });
    expect(estado.set).toHaveBeenCalledWith("sb-token.1", "resto", { path: "/" });
  });

  it("no propaga el error de Next.js al refrescar la sesión en un Server Component", async () => {
    estado.set.mockImplementation(() => {
      throw new Error(ERROR_NEXT);
    });
    await createSupabaseServerClient();
    expect(() => estado.opciones?.cookies.setAll(COOKIES_NUEVAS)).not.toThrow();
    expect(estado.set).toHaveBeenCalled();
  });
});
