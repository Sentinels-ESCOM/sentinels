import { describe, expect, it } from "vitest";
import { partirRuta, rutaVisible } from "@/lib/tablero";

// S043-P2: los analizadores en Windows guardan rutas con «\»; la pantalla siempre las muestra con «/».
describe("rutaVisible", () => {
  it("cambia la barra invertida por «/» y no toca las rutas que ya tienen «/»", () => {
    expect(rutaVisible("tests\\test_pedidos.py")).toBe("tests/test_pedidos.py");
    expect(rutaVisible("app\\modelos\\cliente.py")).toBe("app/modelos/cliente.py");
    expect(rutaVisible("app/main.py")).toBe("app/main.py");
    expect(rutaVisible("main.py")).toBe("main.py");
  });

  it("partirRuta separa directorio y archivo también con la barra invertida", () => {
    expect(partirRuta("tests\\test_pedidos.py")).toEqual({ dir: "tests/", base: "test_pedidos.py" });
    expect(partirRuta("a\\b/c.py")).toEqual({ dir: "a/b/", base: "c.py" });
  });
});
