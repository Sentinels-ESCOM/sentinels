import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson, ErrorApi } from "@/lib/api";
import {
  alternarRegla,
  esAdministrador,
  guardarConfiguracion,
  leerConfiguracion,
  leerCuota,
  MENSAJE_SIN_PERMISO,
  resumenCambios,
  type ConfiguracionAdmin,
} from "./administracion";

vi.mock("@/lib/api", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/api")>()),
  apiJson: vi.fn(),
}));

// Escrita a mano con la forma de GET /admin/configuracion (api/app/rutas/admin.py).
const CONFIG: ConfiguracionAdmin = {
  consultas_ia_por_dia: 20,
  reglas_apagadas: [],
  proveedor: "gemini",
  origen: "entorno",
  actualizado_en: null,
  reglas_disponibles: ["ruff D100", "ruff E501", "ruff F401"],
  proveedores_disponibles: ["gemini", "claude"],
};

describe("leerConfiguracion", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("con una cuenta administradora devuelve la configuración lista", async () => {
    vi.mocked(apiJson).mockResolvedValue(CONFIG);
    await expect(leerConfiguracion()).resolves.toEqual({ tipo: "lista", configuracion: CONFIG });
    // S042-P3 (l): la lectura va con la señal que la corta si el servidor no responde
    expect(apiJson).toHaveBeenCalledWith("/admin/configuracion", { signal: expect.any(AbortSignal) });
  });

  it("con una cuenta que no es administradora (403) dice «sin permiso»", async () => {
    vi.mocked(apiJson).mockRejectedValue(
      new ErrorApi("Solo una cuenta administradora puede ver y cambiar la configuración.", 403),
    );
    await expect(leerConfiguracion()).resolves.toEqual({
      tipo: "sin-permiso",
      mensaje: MENSAJE_SIN_PERMISO,
    });
  });

  it("si la API falla, devuelve el error con su mensaje (nunca datos de ejemplo)", async () => {
    vi.mocked(apiJson).mockRejectedValue(
      new ErrorApi("El servicio externo no respondió; lo demás sigue funcionando.", 503),
    );
    await expect(leerConfiguracion()).resolves.toEqual({
      tipo: "error",
      mensaje: "El servicio externo no respondió; lo demás sigue funcionando.",
    });
  });

  it("una respuesta con otra forma es un error", async () => {
    vi.mocked(apiJson).mockResolvedValue({ consultas_ia_por_dia: "veinte" });
    expect((await leerConfiguracion()).tipo).toBe("error");
  });
});

describe("guardarConfiguracion", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("manda PUT con los tres valores y devuelve lo guardado", async () => {
    const guardada = { ...CONFIG, consultas_ia_por_dia: 5, reglas_apagadas: ["ruff E501"], origen: "administrador" };
    vi.mocked(apiJson).mockResolvedValue(guardada);
    const entrada = { consultas_ia_por_dia: 5, reglas_apagadas: ["ruff E501"], proveedor: "claude" as const };

    await expect(guardarConfiguracion(entrada)).resolves.toEqual({ tipo: "lista", configuracion: guardada });
    expect(apiJson).toHaveBeenCalledWith("/admin/configuracion", {
      method: "PUT",
      body: JSON.stringify(entrada),
    });
  });
});

describe("esAdministrador", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("true solo si la API dice administrador: true", async () => {
    vi.mocked(apiJson).mockResolvedValue({ administrador: true });
    await expect(esAdministrador()).resolves.toBe(true);
    vi.mocked(apiJson).mockResolvedValue({ administrador: false });
    await expect(esAdministrador()).resolves.toBe(false);
  });

  it("ante un error no muestra el enlace", async () => {
    vi.mocked(apiJson).mockRejectedValue(new ErrorApi("caída", 503));
    await expect(esAdministrador()).resolves.toBe(false);
  });
});

describe("validación y resumen", () => {
  it("la cuota acepta enteros de 0 a 1000 y nada más", () => {
    expect(leerCuota("0")).toBe(0);
    expect(leerCuota(" 25 ")).toBe(25);
    expect(leerCuota("1000")).toBe(1000);
    expect(leerCuota("1001")).toBeNull();
    expect(leerCuota("-1")).toBeNull();
    expect(leerCuota("2.5")).toBeNull();
    expect(leerCuota("")).toBeNull();
  });

  it("alternar una regla la apaga y la vuelve a encender", () => {
    expect(alternarRegla([], "ruff E501")).toEqual(["ruff E501"]);
    expect(alternarRegla(["ruff F401", "ruff E501"], "ruff E501")).toEqual(["ruff F401"]);
  });

  it("el resumen dice qué cambia, en frases", () => {
    expect(
      resumenCambios(CONFIG, { consultas_ia_por_dia: 5, reglas_apagadas: ["ruff E501"], proveedor: "claude" }),
    ).toEqual([
      "Consultas de IA por día: 20 → 5.",
      "Se apagan: ruff E501.",
      "Modelo: Google Gemini → Claude Haiku. Cada persona tendrá que aceptar otra vez el envío al nuevo proveedor.",
    ]);
    expect(resumenCambios(CONFIG, { consultas_ia_por_dia: 20, reglas_apagadas: [], proveedor: "gemini" })).toEqual([]);
  });
});

// S042-P3 (T09.3): dejar la cuota en 0 se advierte en el diálogo de confirmación.
describe("resumenCambios con cuota 0", () => {
  const ANTES: ConfiguracionAdmin = {
    consultas_ia_por_dia: 7,
    reglas_apagadas: [],
    proveedor: "gemini",
    origen: "administrador",
    actualizado_en: null,
    reglas_disponibles: [],
    proveedores_disponibles: ["gemini", "claude"],
  };

  it("bajar a 0 agrega la advertencia justo después del cambio", () => {
    expect(
      resumenCambios(ANTES, { consultas_ia_por_dia: 0, reglas_apagadas: [], proveedor: "gemini" }),
    ).toEqual([
      "Consultas de IA por día: 7 → 0.",
      "Con 0, nadie podrá usar la IA hasta que vuelvas a subir la cuota.",
    ]);
  });

  it("otro número, o un 0 que ya estaba guardado, no advierte", () => {
    expect(
      resumenCambios(ANTES, { consultas_ia_por_dia: 3, reglas_apagadas: [], proveedor: "gemini" }),
    ).toEqual(["Consultas de IA por día: 7 → 3."]);
    expect(
      resumenCambios(
        { ...ANTES, consultas_ia_por_dia: 0 },
        { consultas_ia_por_dia: 0, reglas_apagadas: [], proveedor: "claude" },
      ).join(" "),
    ).not.toContain("Con 0");
  });
});
