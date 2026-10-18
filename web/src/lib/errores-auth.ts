const MENSAJE_ERROR_GENERICO =
  "Ocurrió un error inesperado. Inténtalo de nuevo.";

const MENSAJES_POR_CODIGO: Record<string, string> = {
  invalid_credentials: "El correo o la contraseña no son correctos.",
  weak_password:
    "La contraseña es muy débil. Elige una más larga y con letras y números.",
  email_not_confirmed:
    "Aún no confirmas tu correo. Revisa tu bandeja y abre el enlace de confirmación.",
  over_email_send_rate_limit:
    "Se enviaron demasiados correos. Espera unos minutos e inténtalo de nuevo.",
  email_address_not_authorized:
    "Esta dirección de correo no está autorizada para registrarse.",
  user_already_exists: "Ya existe una cuenta con este correo.",
};

const CLASIFICADORES_LEGADOS: {
  codigo: keyof typeof MENSAJES_POR_CODIGO;
  estados: number[];
  mensaje: RegExp;
}[] = [
  {
    codigo: "invalid_credentials",
    estados: [400],
    mensaje: /^(invalid login credentials|invalid credentials)\.?$/i,
  },
  {
    codigo: "weak_password",
    estados: [422],
    mensaje: /^(weak password|password is too weak)\.?$/i,
  },
  {
    codigo: "email_not_confirmed",
    estados: [400],
    mensaje: /^email not confirmed\.?$/i,
  },
  {
    codigo: "over_email_send_rate_limit",
    estados: [429],
    mensaje: /^(too many emails|email rate limit exceeded)\.?$/i,
  },
  {
    codigo: "email_address_not_authorized",
    estados: [400, 403],
    mensaje: /^email address (is )?not authorized\.?$/i,
  },
  {
    codigo: "user_already_exists",
    estados: [422],
    mensaje: /^user already (registered|exists)\.?$/i,
  },
];

export const INVALID_RECOVERY_LINK_MESSAGE =
  "El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo.";

function getErrorProperty(error: unknown, key: string): unknown {
  if (typeof error !== "object" || error === null || !(key in error)) {
    return undefined;
  }

  return (error as Record<string, unknown>)[key];
}

export function getAuthErrorMessage(error: unknown): string {
  const code = getErrorProperty(error, "code");
  if (typeof code === "string" && MENSAJES_POR_CODIGO[code]) {
    return MENSAJES_POR_CODIGO[code];
  }

  const status = getErrorProperty(error, "status");
  const message = getErrorProperty(error, "message");
  if (typeof status === "number" && typeof message === "string") {
    const legacyMatch = CLASIFICADORES_LEGADOS.find(
      (entry) => entry.estados.includes(status) && entry.mensaje.test(message),
    );
    if (legacyMatch) {
      return MENSAJES_POR_CODIGO[legacyMatch.codigo];
    }
  }

  return MENSAJE_ERROR_GENERICO;
}
