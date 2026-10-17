import { describe, expect, it } from "vitest";
import { getAuthErrorMessage } from "@/lib/errores-auth";

const casosPorCodigo = [
  {
    codigo: "invalid_credentials",
    esperado: "El correo o la contraseña no son correctos.",
  },
  {
    codigo: "weak_password",
    esperado:
      "La contraseña es muy débil. Elige una más larga y con letras y números.",
  },
  {
    codigo: "email_not_confirmed",
    esperado:
      "Aún no confirmas tu correo. Revisa tu bandeja y abre el enlace de confirmación.",
  },
  {
    codigo: "over_email_send_rate_limit",
    esperado:
      "Se enviaron demasiados correos. Espera unos minutos e inténtalo de nuevo.",
  },
  {
    codigo: "email_address_not_authorized",
    esperado:
      "Esta dirección de correo no está autorizada para registrarse.",
  },
  {
    codigo: "user_already_exists",
    esperado: "Ya existe una cuenta con este correo.",
  },
];

describe("getAuthErrorMessage", () => {
  it.each(casosPorCodigo)(
    "traduce el código $codigo",
    ({ codigo, esperado }) => {
      expect(getAuthErrorMessage({ code: codigo })).toBe(esperado);
    },
  );

  it("devuelve el mensaje genérico para códigos desconocidos", () => {
    expect(getAuthErrorMessage({ code: "otro_codigo" })).toBe(
      "Ocurrió un error inesperado. Inténtalo de nuevo.",
    );
  });

  it.each(casosPorCodigo)(
    "no muestra el código $codigo",
    ({ codigo }) => {
      expect(getAuthErrorMessage({ code: codigo })).not.toContain(codigo);
    },
  );

  it("no muestra el mensaje crudo de un error desconocido", () => {
    const mensajeCrudo = "AuthApiError: algo_interno_xyz";
    const mensaje = getAuthErrorMessage({
      code: "unknown_internal_code",
      message: mensajeCrudo,
    });

    expect(mensaje).toBe("Ocurrió un error inesperado. Inténtalo de nuevo.");
    expect(mensaje).not.toContain(mensajeCrudo);
  });

  it("clasifica errores legados por status y mensaje sin mostrarlos", () => {
    const mensajeCrudo = "Invalid login credentials";
    const mensaje = getAuthErrorMessage({
      status: 400,
      message: mensajeCrudo,
    });

    expect(mensaje).toBe("El correo o la contraseña no son correctos.");
    expect(mensaje).not.toContain(mensajeCrudo);
  });
});
