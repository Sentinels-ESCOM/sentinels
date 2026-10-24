import { describe, expect, it, vi } from "vitest";
import { cerrarSesion } from "./cerrar-sesion";

describe("cerrarSesion", () => {
  it("cierra la sesión antes de redirigir", async () => {
    const signOut = vi.fn().mockResolvedValue({ error: null });
    const redirigir = vi.fn();

    await cerrarSesion(signOut, redirigir);

    expect(signOut).toHaveBeenCalledOnce();
    expect(redirigir).toHaveBeenCalledOnce();
  });

  it("no redirige si Supabase no pudo cerrar la sesión", async () => {
    const signOut = vi.fn().mockResolvedValue({ error: new Error("fallo") });
    const redirigir = vi.fn();

    await expect(cerrarSesion(signOut, redirigir)).rejects.toThrow(
      "No se pudo cerrar la sesión.",
    );
    expect(redirigir).not.toHaveBeenCalled();
  });
});
