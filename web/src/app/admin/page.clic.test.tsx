// @vitest-environment jsdom
import React from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import type { ConfiguracionAdmin, EntradaConfiguracion } from "@/lib/administracion";

// S042-P3 (a): guardar en Administración con clic real sobre la PÁGINA (no solo el formulario).
// El defecto: al guardar llegaba otra configuración, el formulario se desmontaba por su `key` y el
// aviso «Configuración guardada» nunca se pintaba. Los textos esperados están escritos a mano.

const api = vi.hoisted(() => ({
  leer: vi.fn(),
  guardar: vi.fn(),
}));

vi.mock("@/lib/administracion", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/administracion")>()),
  leerConfiguracion: api.leer,
  guardarConfiguracion: api.guardar,
}));

import AdministracionPage from "./page";

const GUARDADA: ConfiguracionAdmin = {
  consultas_ia_por_dia: 7,
  reglas_apagadas: [],
  proveedor: "gemini",
  origen: "administrador",
  actualizado_en: "2026-11-21T12:00:00Z",
  reglas_disponibles: ["ruff D100", "ruff E501"],
  proveedores_disponibles: ["gemini", "claude"],
};

beforeEach(() => {
  api.leer.mockReset();
  api.guardar.mockReset();
  api.leer.mockResolvedValue({ tipo: "lista", configuracion: GUARDADA });
});

afterEach(cleanup);

async function escribirCuotaYGuardar(cuota: string) {
  render(<AdministracionPage />);
  const campo = (await screen.findByLabelText(/Consultas por día/)) as HTMLInputElement;
  expect(campo.value).toBe("7");
  fireEvent.change(campo, { target: { value: cuota } });
  fireEvent.click(screen.getByRole("button", { name: "Guardar cambios" }));
  return screen.findByRole("alertdialog");
}

describe("Administración: guardar con clic", () => {
  it("al guardar se ve «Configuración guardada» y el formulario queda con lo guardado", async () => {
    api.guardar.mockImplementation(async (entrada: EntradaConfiguracion) => ({
      tipo: "lista",
      configuracion: { ...GUARDADA, ...entrada, actualizado_en: "2026-11-30T18:00:00Z" },
    }));

    const dialogo = await escribirCuotaYGuardar("9");
    expect(dialogo.textContent).toContain("Consultas de IA por día: 7 → 9.");
    fireEvent.click(screen.getByRole("button", { name: "Sí, guardar" }));

    const aviso = await screen.findByText(
      "Configuración guardada. Aplica desde el siguiente análisis o consulta.",
    );
    expect(aviso.closest('[role="status"]')).not.toBeNull();
    expect(api.guardar).toHaveBeenCalledTimes(1);
    expect(api.guardar).toHaveBeenCalledWith({
      consultas_ia_por_dia: 9,
      reglas_apagadas: [],
      proveedor: "gemini",
    });
    expect((screen.getByLabelText(/Consultas por día/) as HTMLInputElement).value).toBe("9");
    await waitFor(() => expect(screen.queryByRole("alertdialog")).toBeNull());
  });

  it("al volver a cambiar algo, el aviso del guardado anterior se quita", async () => {
    api.guardar.mockImplementation(async (entrada: EntradaConfiguracion) => ({
      tipo: "lista",
      configuracion: { ...GUARDADA, ...entrada, actualizado_en: "2026-11-30T18:00:00Z" },
    }));
    await escribirCuotaYGuardar("9");
    fireEvent.click(screen.getByRole("button", { name: "Sí, guardar" }));
    await screen.findByText("Configuración guardada. Aplica desde el siguiente análisis o consulta.");

    fireEvent.change(screen.getByLabelText(/Consultas por día/), { target: { value: "10" } });

    expect(screen.queryByText(/Configuración guardada/)).toBeNull();
  });

  it("si guardar falla, el error se ve y lo escrito no se pierde", async () => {
    api.guardar.mockResolvedValue({
      tipo: "error",
      mensaje: "No se pudo guardar la configuración. Inténtalo de nuevo.",
    });

    await escribirCuotaYGuardar("9");
    fireEvent.click(screen.getByRole("button", { name: "Sí, guardar" }));

    const aviso = await screen.findByText("No se pudo guardar la configuración. Inténtalo de nuevo.");
    expect(aviso.closest('[role="alert"]')).not.toBeNull();
    expect((screen.getByLabelText(/Consultas por día/) as HTMLInputElement).value).toBe("9");
  });

  it("con cuota 0 el diálogo advierte que nadie podrá usar la IA (T09.3)", async () => {
    const dialogo = await escribirCuotaYGuardar("0");
    expect(dialogo.textContent).toContain("Consultas de IA por día: 7 → 0.");
    expect(dialogo.textContent).toContain(
      "Con 0, nadie podrá usar la IA hasta que vuelvas a subir la cuota.",
    );
    expect(api.guardar).not.toHaveBeenCalled();
  });

  it("la última modificación se lee como fecha, no en formato ISO", async () => {
    render(<AdministracionPage />);
    const linea = await screen.findByText(/Última modificación:/);
    expect(linea.textContent).toMatch(/^Última modificación: \d{1,2} nov 2026, \d{2}:00\.$/);
    expect(linea.textContent).not.toContain("2026-11-21T12:00:00Z");
  });
});
