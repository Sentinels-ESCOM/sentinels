import { beforeEach, describe, expect, it, vi } from "vitest";
import { apiJson, ErrorApi } from "@/lib/api";
import {
  avisarConsultaIa,
  consultarCuotaIa,
  EVENTO_CUOTA_IA,
  recordarCuotaIa,
  suscribirCuotaIa,
  textoConsumoIa,
  textoCuotaIa,
  textoGastoConsulta,
  textoSinCuota,
  ultimaCuotaConocida,
} from "./cuota-ia";

vi.mock("@/lib/api", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/api")>()),
  apiJson: vi.fn(),
}));

describe("consultarCuotaIa", () => {
  beforeEach(() => {
    vi.mocked(apiJson).mockReset();
  });

  it("devuelve los tres enteros del contrato de GET /cuota", async () => {
    vi.mocked(apiJson).mockResolvedValue({
      usadas: 2,
      limite: 10,
      restantes: 8,
    });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "lista",
      cuota: { usadas: 2, limite: 10, restantes: 8 },
    });
    expect(apiJson).toHaveBeenCalledWith("/cuota");
  });

  it("acepta la cuota agotada sin convertir cero en un error", async () => {
    vi.mocked(apiJson).mockResolvedValue({
      usadas: 20,
      limite: 20,
      restantes: 0,
    });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "lista",
      cuota: { usadas: 20, limite: 20, restantes: 0 },
    });
  });

  it("formatea el texto visible exactamente como lo pide A37.3", () => {
    expect(textoCuotaIa({ usadas: 2, limite: 10, restantes: 8 })).toBe(
      "Consultas de IA hoy: 8 de 10",
    );
    expect(textoCuotaIa({ usadas: 20, limite: 20, restantes: 0 })).toBe(
      "Consultas de IA hoy: 0 de 20",
    );
  });

  it("muestra el mensaje explícito si el endpoint responde 401", async () => {
    vi.mocked(apiJson).mockRejectedValue(new ErrorApi("Inicia sesión para continuar.", 401));

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });

  it("muestra el mismo mensaje si la API no responde y no inventa cifras", async () => {
    vi.mocked(apiJson).mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });

  it("rechaza respuestas incompletas o inconsistentes sin inventar valores", async () => {
    vi.mocked(apiJson).mockResolvedValue({ usadas: 0, limite: 10 });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });

    vi.mocked(apiJson).mockResolvedValue({
      usadas: 2,
      limite: 10,
      restantes: 2,
    });

    await expect(consultarCuotaIa()).resolves.toEqual({
      tipo: "error",
      mensaje: "No se pudo leer la cuota de IA",
    });
  });
});

describe("cuánto gasta cada consulta (SP7-A22.1)", () => {
  it("junto a la cuota del encabezado", () => {
    expect(textoGastoConsulta()).toBe("cada consulta usa 1");
  });

  it("bajo cada botón de IA, con y sin las restantes", () => {
    // S042-P3 (T09.7): sin el límite real no se escribe ningún número; con él, el que llegó.
    expect(textoConsumoIa()).toBe("Usa 1 de tus consultas de IA del día.");
    expect(textoConsumoIa(null)).toBe("Usa 1 de tus consultas de IA del día.");
    expect(textoConsumoIa(8)).toBe("Usa 1 de tus consultas de IA del día · te quedan 8.");
    expect(textoConsumoIa(0, 20)).toBe("Usa 1 de las 20 consultas de IA del día · te quedan 0.");
    expect(textoConsumoIa(3, 7)).toBe("Usa 1 de las 7 consultas de IA del día · te quedan 3.");
    expect(textoConsumoIa(null, 7)).toBe("Usa 1 de las 7 consultas de IA del día.");
  });

  it("el aviso de cuota agotada nombra el límite real o no dice ningún número", () => {
    expect(textoSinCuota(7)).toBe(
      "Usaste las 7 consultas de IA de hoy. Mañana vuelves a tener 7. Lo que detectó el motor sigue disponible.",
    );
    expect(textoSinCuota()).toBe(
      "Usaste todas tus consultas de IA de hoy. Mañana vuelves a tenerlas. Lo que detectó el motor sigue disponible.",
    );
    expect(textoSinCuota(null)).not.toMatch(/\d/);
  });

  it("recuerda la cuota que respondió GET /cuota y avisa a quien la muestra", async () => {
    recordarCuotaIa(null);
    expect(ultimaCuotaConocida()).toBeNull();
    const avisos = vi.fn();
    const dejar = suscribirCuotaIa(avisos);
    vi.mocked(apiJson).mockResolvedValueOnce({ usadas: 2, limite: 7, restantes: 5 });

    await consultarCuotaIa();

    expect(ultimaCuotaConocida()).toEqual({ usadas: 2, limite: 7, restantes: 5 });
    expect(avisos).toHaveBeenCalledTimes(1);
    dejar();
    recordarCuotaIa(null);
    expect(avisos).toHaveBeenCalledTimes(1);
  });

  it("avisa al encabezado que vuelva a leer la cuota", () => {
    const destino = new EventTarget();
    vi.stubGlobal("window", destino);
    const oyente = vi.fn();
    destino.addEventListener(EVENTO_CUOTA_IA, oyente);
    avisarConsultaIa();
    expect(oyente).toHaveBeenCalledTimes(1);
    vi.unstubAllGlobals();
  });
});
