import { describe, expect, it } from "vitest";

describe("prueba roja a propósito (A17.4)", () => {
  it("falla para demostrar que la CI bloquea", () => {
    expect(1).toBe(2);
  });
});
