import { describe, expect, it, vi } from "vitest";
import { ejecutarConsultaUnaVez } from "@/lib/consulta-ia-segura";

function promesaDiferida<T>() {
  let resolver!: (valor: T) => void;
  const promesa = new Promise<T>((resolve) => {
    resolver = resolve;
  });
  return { promesa, resolver };
}

describe("protección síncrona de envíos de IA", () => {
  it.each(["explicación", "alternativas", "resumen"])(
    "%s: dos envíos consecutivos hacen una sola llamada",
    async () => {
      const bloqueo = { current: false };
      const diferida = promesaDiferida<string>();
      const solicitar = vi.fn(() => diferida.promesa);

      const primerEnvio = ejecutarConsultaUnaVez(bloqueo, solicitar);
      const segundoEnvio = ejecutarConsultaUnaVez(bloqueo, solicitar);

      expect(solicitar).toHaveBeenCalledTimes(1);
      diferida.resolver("listo");
      await expect(primerEnvio).resolves.toBe("listo");
      await expect(segundoEnvio).resolves.toBeUndefined();
      expect(bloqueo.current).toBe(false);
    },
  );

  it.each(["explicación", "alternativas", "resumen"])(
    "%s: dos reintentos consecutivos tras un fallo hacen una sola llamada",
    async () => {
      const bloqueo = { current: false };
      const diferida = promesaDiferida<string>();
      const solicitar = vi.fn()
        .mockRejectedValueOnce(new Error("falló la primera consulta"))
        .mockReturnValueOnce(diferida.promesa);

      await expect(ejecutarConsultaUnaVez(bloqueo, solicitar)).rejects.toThrow(
        "falló la primera consulta",
      );
      const primerReintento = ejecutarConsultaUnaVez(bloqueo, solicitar);
      const segundoReintento = ejecutarConsultaUnaVez(bloqueo, solicitar);

      expect(solicitar).toHaveBeenCalledTimes(2);
      diferida.resolver("reintentado");
      await expect(primerReintento).resolves.toBe("reintentado");
      await expect(segundoReintento).resolves.toBeUndefined();
      expect(bloqueo.current).toBe(false);
    },
  );
});
