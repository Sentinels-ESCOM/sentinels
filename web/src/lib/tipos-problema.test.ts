import { describe, expect, it } from "vitest";
import { contarPorTipo, nombreRf, tipoDe } from "@/lib/tipos-problema";

describe("tipoDe", () => {
  it("deduce el tipo del RF cuando la API no manda eje", () => {
    expect(tipoDe({ rf: "RF-07" })).toBe("buenas-practicas");
    expect(tipoDe({ rf: "RF-12" })).toBe("buenas-practicas");
    expect(tipoDe({ rf: "RF-13" })).toBe("seguridad");
    expect(tipoDe({ rf: "RF-16" })).toBe("seguridad");
  });

  it("usa el eje de la API cuando viene, en sus dos grafías", () => {
    expect(tipoDe({ rf: "RF-07", eje: "seguridad" })).toBe("seguridad");
    expect(tipoDe({ rf: "RF-14", eje: "buenas prácticas" })).toBe("buenas-practicas");
    expect(tipoDe({ rf: "RF-14", eje: "buenas_prácticas" })).toBe("buenas-practicas");
  });

  it("RF-18 es optimización, por su RF y por el eje en sus tres grafías (SP7-A18)", () => {
    expect(tipoDe({ rf: "RF-18" })).toBe("optimizacion");
    expect(tipoDe({ rf: "RF-07", eje: "optimización" })).toBe("optimizacion");
    expect(tipoDe({ rf: "RF-07", eje: "optimizacion" })).toBe("optimizacion");
    expect(tipoDe({ rf: "RF-07", eje: "Optimización" })).toBe("optimizacion");
    expect(tipoDe({ rf: "RF-18", eje: "seguridad" })).toBe("seguridad");
  });
});

describe("nombreRf", () => {
  it("antepone el id al nombre corto", () => {
    expect(nombreRf("RF-14")).toBe("RF-14 Inyección SQL");
    expect(nombreRf("RF-15")).toBe("RF-15 Secretos en el código");
    expect(nombreRf("RF-18")).toBe("RF-18 Patrones ineficientes");
  });

  it("deja solo el id si el RF no tiene nombre", () => {
    expect(nombreRf("RF-99")).toBe("RF-99");
  });
});

describe("contarPorTipo", () => {
  const lista = [
    { rf: "RF-07" },
    { rf: "RF-07" },
    { rf: "RF-12" },
    { rf: "RF-14" },
    { rf: "RF-15" },
    { rf: "RF-14" },
    { rf: "RF-18" },
    { rf: "RF-09", eje: "optimización" as const },
  ];

  it("cuenta por tipo y por RF, y los totales suman los renglones de la lista", () => {
    const [bp, seg, opt] = contarPorTipo(lista);
    expect(bp).toEqual({
      tipo: "buenas-practicas",
      total: 3,
      porRf: [
        { rf: "RF-07", total: 2 },
        { rf: "RF-12", total: 1 },
      ],
    });
    expect(seg).toEqual({
      tipo: "seguridad",
      total: 3,
      porRf: [
        { rf: "RF-14", total: 2 },
        { rf: "RF-15", total: 1 },
      ],
    });
    expect(opt).toEqual({
      tipo: "optimizacion",
      total: 2,
      porRf: [
        { rf: "RF-09", total: 1 },
        { rf: "RF-18", total: 1 },
      ],
    });
    expect(bp.total + seg.total + opt.total).toBe(8);
  });

  it("muestra los tres tipos aunque no haya hallazgos", () => {
    expect(contarPorTipo([])).toEqual([
      { tipo: "buenas-practicas", total: 0, porRf: [] },
      { tipo: "seguridad", total: 0, porRf: [] },
      { tipo: "optimizacion", total: 0, porRf: [] },
    ]);
  });
});
