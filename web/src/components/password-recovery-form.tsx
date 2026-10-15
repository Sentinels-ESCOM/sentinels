"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

const RESET_REQUEST_MESSAGE =
  "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña.";
const PASSWORD_UPDATED_MESSAGE =
  "Tu contraseña se actualizó. Ya puedes iniciar sesión.";
const WEAK_PASSWORD_MESSAGE =
  "La contraseña no cumple los requisitos mínimos de seguridad.";
const GENERIC_ERROR_MESSAGE = "No se pudo completar la solicitud.";
const INVALID_RECOVERY_LINK_MESSAGE =
  "El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo.";

function getPasswordUpdateErrorMessage(error: unknown) {
  if (
    typeof error === "object" &&
    error !== null &&
    "code" in error &&
    error.code === "weak_password"
  ) {
    return WEAK_PASSWORD_MESSAGE;
  }

  return GENERIC_ERROR_MESSAGE;
}

export function PasswordRecoveryRequestForm() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const callbackUrl = new URL("/auth/callback", window.location.origin);
      callbackUrl.searchParams.set("next", "/nueva-contrasena");

      const { error: resetError } =
        await createSupabaseBrowserClient().auth.resetPasswordForEmail(email, {
          redirectTo: callbackUrl.toString(),
        });

      if (resetError && resetError.code !== "user_not_found") {
        setError(GENERIC_ERROR_MESSAGE);
        return;
      }

      setMessage(RESET_REQUEST_MESSAGE);
    } catch {
      setError(GENERIC_ERROR_MESSAGE);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-fondo px-6 py-12 text-texto">
      <section className="w-full max-w-md rounded-2xl border border-borde bg-superficie p-8 shadow-xl">
        <Link
          href="/"
          className="text-sm font-semibold text-marca underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
        >
          Sentinels
        </Link>
        <h1 className="mt-6 text-3xl font-semibold tracking-tight">
          Recuperar contraseña
        </h1>
        <p className="mt-2 text-sm text-texto-suave">
          Ingresa el correo de tu cuenta para recibir un enlace de recuperación.
        </p>

        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <label className="block text-sm font-medium text-texto">
            Correo electrónico
            <input
              autoComplete="email"
              className="mt-2 w-full rounded-lg border border-borde bg-superficie px-3 py-2.5 text-texto outline-none focus:border-acento focus:ring-2 focus:ring-acento"
              onChange={(event) => setEmail(event.target.value)}
              required
              type="email"
              value={email}
            />
          </label>

          {error && (
            <p
              className="rounded-lg border border-critica bg-superficie-suave px-3 py-2 text-sm text-critica"
              role="alert"
            >
              {error}
            </p>
          )}
          {message && (
            <p
              className="rounded-lg border border-acento bg-acento-suave px-3 py-2 text-sm text-marca"
              role="status"
            >
              {message}
            </p>
          )}

          <button
            className="w-full rounded-lg bg-acento px-4 py-2.5 font-semibold text-marca transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-60"
            disabled={isSubmitting}
            type="submit"
          >
            {isSubmitting ? "Procesando…" : "Enviar enlace"}
          </button>
        </form>

        <p className="mt-6 text-sm">
          <Link
            className="font-medium text-marca underline underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
            href="/entrar"
          >
            Volver a iniciar sesión
          </Link>
        </p>
      </section>
    </main>
  );
}

type PasswordUpdateFormProps = {
  initialError?: string;
  isRecoverySession: boolean;
};

export function PasswordUpdateForm({
  initialError,
  isRecoverySession,
}: PasswordUpdateFormProps) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState(initialError ?? "");
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const { error: updateError } =
        await createSupabaseBrowserClient().auth.updateUser({ password });

      if (updateError) {
        setError(getPasswordUpdateErrorMessage(updateError));
        return;
      }

      setMessage(PASSWORD_UPDATED_MESSAGE);
    } catch (submissionError) {
      setError(getPasswordUpdateErrorMessage(submissionError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-fondo px-6 py-12 text-texto">
      <section className="w-full max-w-md rounded-2xl border border-borde bg-superficie p-8 shadow-xl">
        <Link
          href="/"
          className="text-sm font-semibold text-marca underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
        >
          Sentinels
        </Link>
        <h1 className="mt-6 text-3xl font-semibold tracking-tight">
          Nueva contraseña
        </h1>
        {!isRecoverySession ? (
          <>
            <p
              className="mt-6 rounded-lg border border-critica bg-superficie-suave px-3 py-2 text-sm text-critica"
              role="alert"
            >
              {error || INVALID_RECOVERY_LINK_MESSAGE}
            </p>
            <Link
              className="mt-6 inline-block font-medium text-marca underline underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
              href="/recuperar"
            >
              Solicitar otro enlace
            </Link>
          </>
        ) : (
          <>
            <p className="mt-2 text-sm text-texto-suave">
              Escribe una contraseña nueva para tu cuenta.
            </p>
            <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
              <label className="block text-sm font-medium text-texto">
                Nueva contraseña
                <input
                  autoComplete="new-password"
                  className="mt-2 w-full rounded-lg border border-borde bg-superficie px-3 py-2.5 text-texto outline-none focus:border-acento focus:ring-2 focus:ring-acento"
                  onChange={(event) => setPassword(event.target.value)}
                  required
                  type="password"
                  value={password}
                />
              </label>

              {error && (
                <p
                  className="rounded-lg border border-critica bg-superficie-suave px-3 py-2 text-sm text-critica"
                  role="alert"
                >
                  {error}
                </p>
              )}
              {message && (
                <p
                  className="rounded-lg border border-acento bg-acento-suave px-3 py-2 text-sm text-marca"
                  role="status"
                >
                  {message}
                </p>
              )}

              <button
                className="w-full rounded-lg bg-acento px-4 py-2.5 font-semibold text-marca transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-60"
                disabled={isSubmitting}
                type="submit"
              >
                {isSubmitting ? "Procesando…" : "Actualizar contraseña"}
              </button>
            </form>
          </>
        )}
        <p className="mt-6 text-sm">
          <Link
            className="font-medium text-marca underline underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
            href="/entrar"
          >
            Ir a iniciar sesión
          </Link>
        </p>
      </section>
    </main>
  );
}
