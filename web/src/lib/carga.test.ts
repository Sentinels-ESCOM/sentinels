import { describe, expect, it } from "vitest";
import { AYUDA_ZIP } from "@/lib/carga";

// S042-P3 (k): el texto quedó viejo tras #378 (el motor ya analiza requirements.txt).
describe("ayuda de la carga por zip", () => {
  it("dice que se analizan los .py y requirements.txt, con el límite y lo que se rechaza", () => {
    expect(AYUDA_ZIP).toBe(
      "Límite máximo 5 MB. Se analizan los archivos .py y requirements.txt; se rechazan binarios y rutas peligrosas (../).",
    );
    expect(AYUDA_ZIP).not.toContain("Solo se analizan archivos .py");
  });
});
