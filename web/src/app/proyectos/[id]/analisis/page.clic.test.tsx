// @vitest-environment jsdom
import React from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { ErrorApi } from "@/lib/api";

// S042-P3: el tablero de hallazgos montado completo, con clic real. La API es un guion por ruta;
// las piezas de IA se sustituyen por dobles mínimos (aquí no se prueba la IA). Los textos
// esperados están escritos a mano.

const guion = vi.hoisted(() => ({
  respuestas: {} as Record<string, () => unknown>,
  obtenerReporte: vi.fn(),
  descargar: vi.fn(),
  montajes: 0,
}));

vi.mock("next/navigation", () => ({
  useParams: () => ({ id: "p-1" }),
  usePathname: () => "/proyectos/p-1/analisis",
  useRouter: () => ({ replace: vi.fn(), push: vi.fn(), refresh: vi.fn() }),
  useSearchParams: () => new URLSearchParams(""),
}));

vi.mock("@/lib/api", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/api")>()),
  apiJson: vi.fn(async (ruta: string) => {
    const responder = guion.respuestas[ruta];
    if (!responder) throw new Error(`ruta sin guion: ${ruta}`);
    return responder();
  }),
}));

vi.mock("@/lib/reporte", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/lib/reporte")>()),
  obtenerReporte: guion.obtenerReporte,
  descargarReporteJson: guion.descargar,
}));

vi.mock("@/components/sentinels/resumen-diagnostico", () => ({
  ResumenDiagnostico: () => <div data-testid="resumen-ia" />,
}));
vi.mock("@/components/sentinels/explicacion-hallazgo", () => ({
  ExplicacionHallazgo: () => <div data-testid="explicacion-ia" />,
}));
// Doble del detalle con ESTADO PROPIO: guarda el número de montaje y un contador de clics, como
// el detalle real guarda las alternativas pedidas. Si React reutiliza la instancia al cambiar de
// hallazgo, ese estado se queda pegado al hallazgo siguiente.
vi.mock("@/components/sentinels/detalle-hallazgo", () => ({
  DetalleHallazgo: function DobleDetalle({ hallazgo }: { hallazgo: { id: string } }) {
    const [montaje] = React.useState(() => ++guion.montajes);
    const [pedidas, setPedidas] = React.useState(0);
    return (
      <div data-testid="detalle" data-hallazgo={hallazgo.id} data-montaje={montaje}>
        <span data-testid="pedidas">{pedidas}</span>
        <button type="button" onClick={() => setPedidas((n) => n + 1)}>
          pedir alternativas
        </button>
      </div>
    );
  },
}));

import TableroAnalisisPage from "./page";

const hallazgo = (id: string, archivo: string, linea: number) => ({
  id,
  archivo,
  linea,
  regla: "ruff F401",
  rf: "RF-09",
  severidad: "baja",
  mensaje: `import sin usar en ${archivo}`,
  instrumento: { nombre: "ruff", version: "0.15.1" },
  estado: "detectado por regla",
  version_motor: "0.1.0",
});

const ANALISIS = {
  analisis_id: "a-1",
  total: 2,
  por_severidad: { baja: 2 },
  por_regla: { "ruff F401": 2 },
  reglas_evaluadas: ["ruff F401"],
  version_motor: "0.1.0",
  creado_en: "2026-11-30T12:00:00Z",
  hallazgos: [hallazgo("h-uno", "app/uno.py", 1), hallazgo("h-dos", "app/dos.py", 2)],
};

beforeEach(() => {
  guion.montajes = 0;
  guion.obtenerReporte.mockReset();
  guion.descargar.mockReset();
  guion.respuestas = {
    "/proyectos/p-1/analisis/ultimo": () => ANALISIS,
    "/proyectos/p-1/archivos": () => ({ archivos: [{ ruta: "app/uno.py", lineas: 3, analizable: true }] }),
    "/proyectos/p-1/contexto": () => ({ texto: "Reglas del negocio.", actualizado_en: null }),
    "/proyectos": () => ({ proyectos: [{ id: "p-1", nombre: "Tienda" }] }),
  };
  vi.stubGlobal("matchMedia", () => ({ matches: true }));
  window.matchMedia = (() => ({ matches: true })) as unknown as typeof window.matchMedia;
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function abrirTablero() {
  render(<TableroAnalisisPage />);
  await screen.findByRole("heading", { name: "Tablero de hallazgos" });
}

describe("Tablero: exportar JSON (i)", () => {
  it("si exportar falla, el error sale en un aviso y el tablero sigue a la vista", async () => {
    guion.obtenerReporte.mockRejectedValue(new ErrorApi("El servicio externo no respondió.", 503));
    await abrirTablero();
    const boton = await screen.findByRole("button", { name: /Exportar JSON/ });
    expect(await screen.findAllByText("import sin usar en app/uno.py")).not.toHaveLength(0);

    fireEvent.click(boton);

    const aviso = await screen.findByText(
      "No se pudo exportar el reporte en JSON: El servicio externo no respondió.",
    );
    expect(aviso.closest('[role="alert"]')).not.toBeNull();
    // Lo que ya estaba cargado no se borra: siguen los hallazgos y los botones del análisis
    expect(screen.getAllByText("import sin usar en app/uno.py")).not.toHaveLength(0);
    expect(screen.getAllByText("import sin usar en app/dos.py")).not.toHaveLength(0);
    expect(screen.getByRole("button", { name: /Exportar JSON/ })).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Reintentar" })).toBeNull();
    expect(guion.descargar).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole("button", { name: "Cerrar" }));
    await waitFor(() => expect(screen.queryByText(/No se pudo exportar/)).toBeNull());
  });

  it("si exportar sale bien, descarga y no avisa nada", async () => {
    guion.obtenerReporte.mockResolvedValue({ proyecto: { id: "p-1", nombre: "Tienda" } });
    await abrirTablero();
    fireEvent.click(await screen.findByRole("button", { name: /Exportar JSON/ }));
    await waitFor(() => expect(guion.descargar).toHaveBeenCalledTimes(1));
    expect(screen.queryByText(/No se pudo exportar/)).toBeNull();
  });
});

describe("Tablero: detalle por hallazgo (h)", () => {
  // El detalle puede pintarse más de una vez (lista y panel); se revisan todas las copias.
  const detalles = () => screen.getAllByTestId("detalle");
  const pedidas = () => screen.getAllByTestId("pedidas").map((e) => e.textContent);

  it("al pasar a otro hallazgo, lo pedido para el anterior no se queda a la vista", async () => {
    await abrirTablero();
    fireEvent.click((await screen.findAllByRole("button", { name: /uno\.py/ }))[0]);
    await waitFor(() => expect(detalles().map((d) => d.getAttribute("data-hallazgo"))).toContain("h-uno"));
    const montajesDelPrimero = detalles().map((d) => d.getAttribute("data-montaje"));
    for (const boton of screen.getAllByRole("button", { name: "pedir alternativas" })) {
      fireEvent.click(boton);
    }
    expect(pedidas().every((n) => n === "1")).toBe(true);

    fireEvent.click(screen.getAllByRole("button", { name: /dos\.py/ })[0]);

    await waitFor(() =>
      expect(detalles().every((d) => d.getAttribute("data-hallazgo") === "h-dos")).toBe(true),
    );
    // Detalle nuevo: su estado arranca en cero y es otro montaje
    expect(pedidas().every((n) => n === "0")).toBe(true);
    for (const d of detalles()) {
      expect(montajesDelPrimero).not.toContain(d.getAttribute("data-montaje"));
    }
  });
});

describe("Tablero: casos de las hojas de pruebas, con la página completa", () => {
  it("(m) un 200 con otra forma muestra el error con «Reintentar», sin romperse", async () => {
    guion.respuestas["/proyectos/p-1/analisis/ultimo"] = () => ({ ok: true });
    await abrirTablero();
    expect(
      await screen.findByText(
        "La API devolvió el análisis con un formato que no se pudo leer. Inténtalo de nuevo.",
      ),
    ).toBeTruthy();
    expect(screen.getByRole("button", { name: "Reintentar" })).toBeTruthy();
  });

  it("(f) un análisis con 0 hallazgos lo dice y no ofrece «Quitar filtros»", async () => {
    guion.respuestas["/proyectos/p-1/analisis/ultimo"] = () => ({
      ...ANALISIS,
      total: 0,
      por_severidad: {},
      por_regla: {},
      hallazgos: [],
    });
    await abrirTablero();
    expect(await screen.findByText("Este análisis no tiene hallazgos.")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Quitar filtros" })).toBeNull();
    expect(screen.queryByText(/coincide con los filtros/)).toBeNull();
  });

  it("(e) sin análisis y sin código: «Subir código» lleva al proyecto y «Analizar código» está deshabilitado con su motivo", async () => {
    guion.respuestas["/proyectos/p-1/analisis/ultimo"] = () => {
      throw new ErrorApi("Este proyecto todavía no se ha analizado.", 404, {
        codigo: "no_encontrado",
        mensaje: "Este proyecto todavía no se ha analizado.",
      });
    };
    guion.respuestas["/proyectos/p-1/archivos"] = () => ({ archivos: [] });
    await abrirTablero();

    const enlace = await screen.findByRole("link", { name: "Subir código" });
    expect(enlace.getAttribute("href")).toBe("/proyectos/p-1");
    const analizar = screen.getByRole("button", { name: "Analizar código" }) as HTMLButtonElement;
    await waitFor(() => expect(analizar.disabled).toBe(true));
    expect(
      screen.getByText(
        "Sube código para poder analizar: el proyecto no tiene archivos que se puedan analizar.",
      ),
    ).toBeTruthy();
  });

  it("(e) con archivos analizables, «Analizar código» sigue activo", async () => {
    await abrirTablero();
    const analizar = (await screen.findByRole("button", { name: "Analizar código" })) as HTMLButtonElement;
    await waitFor(() => expect(screen.queryByText(/Sube código para poder analizar/)).toBeNull());
    expect(analizar.disabled).toBe(false);
  });

  it("(g) sin contexto avisa; con contexto, o si esa consulta falla, no avisa y el tablero sigue", async () => {
    const AVISO = "Este proyecto no tiene contexto; el análisis se hizo solo con el código.";

    guion.respuestas["/proyectos/p-1/contexto"] = () => ({ texto: "", actualizado_en: null });
    await abrirTablero();
    expect(await screen.findByText(AVISO)).toBeTruthy();
    cleanup();

    guion.respuestas["/proyectos/p-1/contexto"] = () => ({ texto: "Reglas.", actualizado_en: null });
    await abrirTablero();
    expect(await screen.findAllByText("import sin usar en app/uno.py")).not.toHaveLength(0);
    expect(screen.queryByText(AVISO)).toBeNull();
    cleanup();

    guion.respuestas["/proyectos/p-1/contexto"] = () => {
      throw new ErrorApi("El servicio externo no respondió.", 503);
    };
    await abrirTablero();
    expect(await screen.findAllByText("import sin usar en app/uno.py")).not.toHaveLength(0);
    expect(screen.queryByText(AVISO)).toBeNull();
  });
});
