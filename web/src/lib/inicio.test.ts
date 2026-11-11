import { describe, expect, it } from "vitest";
import { conteosWeb, esDatosInicio, fechaRelativa, textoSubtitulo } from "./inicio";
import { requiereEncabezado } from "@/components/sentinels/marco-sesion";
import { textoVersiones } from "@/components/sentinels/pie";

// S033-P3 (SP8-A31). Esperados escritos a mano; la hora es la de la Ciudad de México (UTC-6).
const AHORA = new Date("2026-11-11T20:00:00Z"); // mié 11-nov, 14:00 en México

describe("fechaRelativa", () => {
  it.each([
    ["2026-11-11T19:59:40Z", "hace un momento"],
    ["2026-11-11T19:48:00Z", "hace 12 min"],
    ["2026-11-11T18:00:00Z", "hace 2 h"],
    ["2026-11-11T06:30:00Z", "hace 13 h"], // 00:30 de hoy en México
    ["2026-11-11T05:30:00Z", "ayer, 23:30"], // 23:30 del 10-nov en México
    ["2026-11-11T00:41:00Z", "ayer, 18:41"],
    ["2026-10-27T02:00:00Z", "26 oct, 20:00"],
    ["2025-12-31T18:00:00Z", "31 dic 2025, 12:00"],
  ])("%s → %s", (iso, esperado) => {
    expect(fechaRelativa(iso, AHORA)).toBe(esperado);
  });

  it("una fecha que no se lee dice «sin fecha»", () => {
    expect(fechaRelativa("no-es-fecha", AHORA)).toBe("sin fecha");
  });
});

const VALIDO = {
  total_proyectos: 1,
  ultimo_analisis_en: null,
  hallazgos: { crítica: 0, alta: 0, media: 0, baja: 0 },
  proyectos: [{ id: "p1", nombre: "Uno", origen: null, ultimo_analisis: null }],
  actividad: [],
};

describe("esDatosInicio", () => {
  it("acepta la respuesta completa del contrato", () => {
    expect(esDatosInicio(VALIDO)).toBe(true);
  });

  it.each([
    ["sin hallazgos", { ...VALIDO, hallazgos: undefined }],
    ["una severidad negativa", { ...VALIDO, hallazgos: { ...VALIDO.hallazgos, alta: -1 } }],
    ["un proyecto sin nombre", { ...VALIDO, proyectos: [{ id: "p1", origen: null, ultimo_analisis: null }] }],
    ["actividad de otro tipo", { ...VALIDO, actividad: [{ tipo: "resumen", proyecto_id: "p1", proyecto: "Uno", creado_en: "x", total: 0 }] }],
    ["null", null],
  ])("rechaza %s", (_nombre, valor) => {
    expect(esDatosInicio(valor)).toBe(false);
  });
});

describe("textos del inicio", () => {
  it("subtítulo en plural, en singular y sin análisis", () => {
    expect(textoSubtitulo({ ...VALIDO, total_proyectos: 4, ultimo_analisis_en: "2026-11-11T19:48:00Z" }, AHORA)).toBe(
      "4 proyectos · último análisis hace 12 min",
    );
    expect(textoSubtitulo(VALIDO, AHORA)).toBe("1 proyecto · todavía sin análisis");
  });

  it("las severidades de la API (con acento) pasan a las de la web", () => {
    expect(conteosWeb({ crítica: 3, alta: 7, media: 41, baja: 128 })).toEqual({ critica: 3, alta: 7, media: 41, baja: 128 });
  });

  it("el pie junta las versiones que haya, sin teclear ninguna", () => {
    expect(textoVersiones("0.1.0", "0.1.0")).toBe("web 0.1.0 · motor 0.1.0");
    expect(textoVersiones("0.1.0", null)).toBe("web 0.1.0");
    expect(textoVersiones(null, null)).toBe("");
  });
});

describe("dónde va el marco de sesión (barra y pie)", () => {
  it.each(["/inicio", "/proyectos", "/proyectos/abc/analisis", "/ajustes", "/ruta-que-no-existe"])("%s sí", (ruta) => {
    expect(requiereEncabezado(ruta)).toBe(true);
  });

  it.each(["/", "/entrar", "/registro", "/recuperar", "/nueva-contrasena", "/diseno", "/auth/callback", "/github/callback"])(
    "%s no",
    (ruta) => {
      expect(requiereEncabezado(ruta)).toBe(false);
    },
  );
});
