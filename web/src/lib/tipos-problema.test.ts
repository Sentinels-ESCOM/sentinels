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
});

describe("nombreRf", () => {
  it("antepone el id al nombre corto", () => {
    expect(nombreRf("RF-14")).toBe("RF-14 Inyección SQL");
    expect(nombreRf("RF-15")).toBe("RF-15 Secretos en el código");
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
  ];

  it("cuenta por tipo y por RF, y los totales suman los renglones de la lista", () => {
    const [bp, seg] = contarPorTipo(lista);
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
    expect(bp.total + seg.total).toBe(6);
  });

  it("muestra los dos tipos aunque no haya hallazgos", () => {
    expect(contarPorTipo([])).toEqual([
      { tipo: "buenas-practicas", total: 0, porRf: [] },
      { tipo: "seguridad", total: 0, porRf: [] },
    ]);
  });
});
