import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  ESPERA_AVISO_MS,
  leerAvisoDespertando,
  registrarAvisoDePantalla,
  registrarPeticion,
  reiniciarEstadoDespertando,
} from "@/lib/estado-despertando";
import { fetchConLimite } from "@/lib/limite-api";
import { TextoAvisoDespertando } from "@/components/sentinels/aviso-servidor-despertando";
import { TEXTO_DESPERTANDO } from "@/lib/servidor-dormido";

// S043-P3 (punto 3): el aviso global «servidor despertando». Reloj falso: el tiempo lo pongo yo.

beforeEach(() => {
  vi.useFakeTimers();
  reiniciarEstadoDespertando();
});

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("leerAvisoDespertando", () => {
  it("hasta los 5 s no avisa; desde los 5 s avisa con los segundos corridos", () => {
    registrarPeticion(1_000);

    expect(ESPERA_AVISO_MS).toBe(5_000);
    expect(leerAvisoDespertando(1_000 + 4_999)).toEqual({ visible: false });
    expect(leerAvisoDespertando(1_000 + 5_000)).toEqual({ visible: true, segundos: 5 });
    expect(leerAvisoDespertando(1_000 + 12_400)).toEqual({ visible: true, segundos: 12 });
  });

  it("sin peticiones en vuelo no hay aviso", () => {
    expect(leerAvisoDespertando(99_999_999)).toEqual({ visible: false });
  });

  it("se quita solo cuando la API contesta, y no vuelve en esta carga", () => {
    const terminar = registrarPeticion(0);
    expect(leerAvisoDespertando(6_000).visible).toBe(true);

    terminar(true);
    expect(leerAvisoDespertando(6_000)).toEqual({ visible: false });

    registrarPeticion(10_000); // otra petición lenta ya con el servidor despierto
    expect(leerAvisoDespertando(30_000)).toEqual({ visible: false });
  });

  it("una petición que termina sin respuesta (error) quita el aviso pero no da por despierto al servidor", () => {
    const terminar = registrarPeticion(0);
    terminar(false);
    expect(leerAvisoDespertando(6_000)).toEqual({ visible: false });

    registrarPeticion(10_000);
    expect(leerAvisoDespertando(16_000)).toEqual({ visible: true, segundos: 6 });
  });

  it("cuenta desde la petición más vieja que sigue en vuelo", () => {
    registrarPeticion(2_000);
    registrarPeticion(4_000);

    expect(leerAvisoDespertando(7_000)).toEqual({ visible: true, segundos: 5 });
  });

  it("NEGATIVA: si la pantalla ya muestra su aviso, el global se calla (no salen dos)", () => {
    registrarPeticion(0);
    const quitarAvisoDePantalla = registrarAvisoDePantalla();

    expect(leerAvisoDespertando(8_000)).toEqual({ visible: false });

    quitarAvisoDePantalla();
    expect(leerAvisoDespertando(8_000)).toEqual({ visible: true, segundos: 8 });
  });
});

describe("el aviso sigue a las llamadas reales (fetchConLimite)", () => {
  it("una petición que tarda 7 s enciende el aviso con 7 s y lo apaga al contestar", async () => {
    vi.setSystemTime(0);
    let contestar: (r: Response) => void = () => undefined;
    vi.stubGlobal(
      "fetch",
      vi.fn(() => new Promise<Response>((resolver) => (contestar = resolver))),
    );

    const pedir = fetchConLimite("http://api.local/proyectos");
    await vi.advanceTimersByTimeAsync(4_000);
    expect(leerAvisoDespertando(Date.now())).toEqual({ visible: false });

    await vi.advanceTimersByTimeAsync(3_000);
    expect(leerAvisoDespertando(Date.now())).toEqual({ visible: true, segundos: 7 });

    contestar(new Response("{}", { status: 200 }));
    await pedir;
    expect(leerAvisoDespertando(Date.now())).toEqual({ visible: false });
  });
});

describe("TextoAvisoDespertando", () => {
  it("dice el texto de siempre y el contador de segundos", () => {
    const marcado = renderToStaticMarkup(React.createElement(TextoAvisoDespertando, { segundos: 7 }));

    expect(marcado).toContain(TEXTO_DESPERTANDO);
    expect(marcado).toContain(">7 s<");
    expect(marcado).toContain('role="status"');
  });
});
