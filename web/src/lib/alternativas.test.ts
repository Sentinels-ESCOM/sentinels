import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ErrorApi } from "@/lib/api";
import {
  dosAlternativas,
  ningunaRecomendable,
  tresAlternativas,
  unaAlternativa,
} from "@/lib/__fixtures__/alternativas";
import {
  parsearAlternativas,
  resultadoErrorAlternativas,
  solicitarAlternativas,
} from "@/lib/alternativas";
import { ESTADOS_DISEÑO } from "@/lib/reglas-probar";
import type { Hallazgo } from "@/lib/tipos-hallazgo";

vi.mock("@/lib/supabase/client", () => ({
  createSupabaseBrowserClient: () => ({
    auth: {
      getSession: async () => ({
        data: { session: { access_token: "test-access-token" } },
        error: null,
      }),
    },
  }),
}));

const fetchMock = vi.fn<typeof fetch>();
vi.stubGlobal("fetch", fetchMock);

const hallazgo: Hallazgo = {
  id: "hallazgo-1",
  archivo: "src/main.py",
  linea: 12,
  regla: "ruff N802",
  rf: "RF-07",
  severidad: "media",
  mensaje: "El nombre de la función no sigue la convención.",
  instrumento: { nombre: "ruff", version: "0.14.0" },
  estado: "detectado por regla",
  version_motor: "1.0.0",
};

function copiar(valor: unknown): Record<string, unknown> {
  return JSON.parse(JSON.stringify(valor)) as Record<string, unknown>;
}

function quitarCampo(valor: unknown, ruta: string): unknown {
  const copia = copiar(valor);
  const segmentos = ruta.split(".");
  let actual: unknown = copia;

  for (const segmento of segmentos.slice(0, -1)) {
    actual = Array.isArray(actual)
      ? actual[Number(segmento)]
      : (actual as Record<string, unknown>)[segmento];
  }

  delete (actual as Record<string, unknown>)[segmentos.at(-1) as string];
  return copia;
}

describe("parsearAlternativas", () => {
  it.each([
    ["campos obligatorios faltantes", { ...unaAlternativa, modelo: "" }],
    ["más de tres alternativas", { ...tresAlternativas, alternativas: [...tresAlternativas.alternativas, { ...unaAlternativa.alternativas[0], id: "alt-4", recomendada: false }] }],
    ["IDs repetidos", { ...dosAlternativas, alternativas: [{ ...dosAlternativas.alternativas[0], id: "mismo-id" }, { ...dosAlternativas.alternativas[1], id: "mismo-id" }] }],
    ["más de una recomendada", { ...dosAlternativas, alternativas: dosAlternativas.alternativas.map((alternativa) => ({ ...alternativa, recomendada: true })) }],
  ] as const)("rechaza %s", (_caso, invalida) => {
    expect(parsearAlternativas(invalida)).toBeNull();
  });

  it("acepta las fixtures v0.7 válidas reutilizadas por la vista", () => {
    expect(parsearAlternativas(unaAlternativa)).not.toBeNull();
    expect(parsearAlternativas(dosAlternativas)).not.toBeNull();
    expect(parsearAlternativas(tresAlternativas)).not.toBeNull();
    expect(parsearAlternativas(ningunaRecomendable)).not.toBeNull();
  });

  it("rechaza una lista vacía", () => {
    expect(parsearAlternativas({ ...unaAlternativa, alternativas: [] })).toBeNull();
  });

  it("rechaza cuatro o más alternativas", () => {
    const cuatro = [...tresAlternativas.alternativas, { ...unaAlternativa.alternativas[0], id: "alt-4", recomendada: false }];
    const cinco = [...cuatro, { ...unaAlternativa.alternativas[0], id: "alt-5", recomendada: false }];

    expect(parsearAlternativas({ ...tresAlternativas, alternativas: cuatro })).toBeNull();
    expect(parsearAlternativas({ ...tresAlternativas, alternativas: cinco })).toBeNull();
  });

  it("conserva la recomendación enviada por la API sin recalcularla ni reordenarla", () => {
    const respuesta = {
      ...tresAlternativas,
      alternativas: tresAlternativas.alternativas.map((alternativa, indice) => ({
        ...alternativa,
        lineas_cambiadas: indice === 0 ? 99 : indice === 1 ? 1 : 2,
        recomendada: indice === 1,
      })),
    };

    const resultado = parsearAlternativas(respuesta);

    expect(resultado?.alternativas.map(({ id, lineas_cambiadas, recomendada }) => ({ id, lineas_cambiadas, recomendada }))).toEqual([
      { id: "alt-1", lineas_cambiadas: 99, recomendada: false },
      { id: "alt-2", lineas_cambiadas: 1, recomendada: true },
      { id: "alt-3", lineas_cambiadas: 2, recomendada: false },
    ]);
  });

  it("acepta ninguna recomendada y conserva todos los false", () => {
    const resultado = parsearAlternativas(ningunaRecomendable);

    expect(resultado?.alternativas.every((alternativa) => alternativa.recomendada === false)).toBe(true);
  });

  const camposObligatorios = [
    ["raíz.alternativas", "alternativas", unaAlternativa],
    ["raíz.razon_una_sola", "razon_una_sola", unaAlternativa],
    ["raíz.pruebas", "pruebas", unaAlternativa],
    ["raíz.modelo", "modelo", unaAlternativa],
    ["raíz.version", "version", unaAlternativa],
    ["raíz.tokens", "tokens", unaAlternativa],
    ["alternativa.id", "alternativas.0.id", unaAlternativa],
    ["alternativa.diff", "alternativas.0.diff", unaAlternativa],
    ["alternativa.explicacion", "alternativas.0.explicacion", unaAlternativa],
    ["alternativa.veredicto", "alternativas.0.veredicto", unaAlternativa],
    ["alternativa.validacion", "alternativas.0.validacion", unaAlternativa],
    ["alternativa.lineas_cambiadas", "alternativas.0.lineas_cambiadas", unaAlternativa],
    ["alternativa.recomendada", "alternativas.0.recomendada", unaAlternativa],
    ["explicación.que_cambia", "alternativas.0.explicacion.que_cambia", unaAlternativa],
    ["explicación.por_que_resuelve", "alternativas.0.explicacion.por_que_resuelve", unaAlternativa],
    ["explicación.que_conserva", "alternativas.0.explicacion.que_conserva", unaAlternativa],
    ["veredicto.cumple", "alternativas.0.veredicto.cumple", unaAlternativa],
    ["validación.estado", "alternativas.0.validacion.estado", unaAlternativa],
    ["validación.pasan_original", "alternativas.0.validacion.pasan_original", unaAlternativa],
    ["validación.pasan_corregido", "alternativas.0.validacion.pasan_corregido", unaAlternativa],
    ["validación.total", "alternativas.0.validacion.total", unaAlternativa],
    ["validación.rotas", "alternativas.0.validacion.rotas", unaAlternativa],
    ["validación.motivo", "alternativas.0.validacion.motivo", unaAlternativa],
    ["pruebas.origen", "pruebas.origen", unaAlternativa],
    ["pruebas.archivo", "pruebas.archivo", unaAlternativa],
  ] as const;

  it.each(camposObligatorios)("rechaza la respuesta sin %s", (_nombre, ruta, respuesta) => {
    expect(parsearAlternativas(quitarCampo(respuesta, ruta))).toBeNull();
  });

  it.each([
    ["respuesta null", null],
    ["respuesta que no es objeto", "respuesta"],
    ["alternativas que no es lista", { ...unaAlternativa, alternativas: "alt-1" }],
    ["modelo con tipo incorrecto", { ...unaAlternativa, modelo: 7 }],
    ["versión con tipo incorrecto", { ...unaAlternativa, version: false }],
    ["razón con tipo incorrecto", { ...unaAlternativa, razon_una_sola: 7 }],
    ["pruebas con tipo incorrecto", { ...unaAlternativa, pruebas: "proyecto" }],
    ["tokens con tipo incorrecto", { ...unaAlternativa, tokens: "640" }],
    ["id con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], id: 1 }] }],
    ["diff con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], diff: 1 }] }],
    ["explicación con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], explicacion: [] }] }],
    ["veredicto con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], veredicto: "cumple" }] }],
    ["validación con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], validacion: null }] }],
    ["lineas_cambiadas con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], lineas_cambiadas: "1" }] }],
    ["recomendada con tipo incorrecto", { ...unaAlternativa, alternativas: [{ ...unaAlternativa.alternativas[0], recomendada: "sí" }] }],
  ] as const)("rechaza %s", (_caso, invalida) => {
    expect(parsearAlternativas(invalida)).toBeNull();
  });
});

describe("solicitarAlternativas", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    vi.stubEnv("NEXT_PUBLIC_API_URL", "https://api.test");
  });

  afterEach(() => vi.unstubAllEnvs());

  it("envía el hallazgo al endpoint de alternativas y parsea la respuesta", async () => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify(dosAlternativas), { status: 200 }));

    await expect(solicitarAlternativas("proyecto 1", hallazgo)).resolves.toEqual({
      ok: true,
      alternativas: dosAlternativas,
    });
    expect(fetchMock).toHaveBeenCalledWith(
      new URL("/proyectos/proyecto%201/hallazgos/hallazgo-1/alternativas", "https://api.test"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({
          archivo: hallazgo.archivo,
          linea: hallazgo.linea,
          regla: hallazgo.regla,
          severidad: hallazgo.severidad,
        }),
      }),
    );
    const headers = new Headers(fetchMock.mock.calls[0]?.[1]?.headers);
    expect(headers.get("Authorization")).toBe("Bearer test-access-token");
    expect(headers.get("Content-Type")).toBe("application/json");
  });

  it.each([
    [403, "sin-aceptacion", ESTADOS_DISEÑO["403"]],
    [429, "cuota-agotada", ESTADOS_DISEÑO["429"]],
    [503, "servicio-ia", ESTADOS_DISEÑO["503"]],
  ] as const)("mapea HTTP %i con el estado de diseño", async (status, tipo, diseño) => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify({}), { status }));

    await expect(solicitarAlternativas("p-1", hallazgo)).resolves.toMatchObject({
      ok: false,
      status,
      tipo,
      codigo: diseño.codigo,
      titulo: diseño.titulo,
      texto: diseño.texto,
      ...(diseño.boton === undefined ? {} : { boton: diseño.boton }),
    });
  });

  it("mapea un error de red al estado de API apagada del diseño", async () => {
    fetchMock.mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(solicitarAlternativas("p-1", hallazgo)).resolves.toMatchObject({
      ok: false,
      status: null,
      tipo: "red",
      ...ESTADOS_DISEÑO.red,
    });
  });
});

describe("resultadoErrorAlternativas", () => {
  it("conserva el mensaje detail de la API para 403", () => {
    const detail = "Acepta el envío del proyecto antes de usar alternativas.";

    expect(resultadoErrorAlternativas(new ErrorApi(detail, 403))).toMatchObject({
      ok: false,
      status: 403,
      tipo: "sin-aceptacion",
      texto: detail,
    });
  });
});
