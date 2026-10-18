"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import {
  CircleAlert,
  CircleCheck,
  CircleX,
  Info,
  Loader2,
} from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  getAuthErrorMessage,
  INVALID_RECOVERY_LINK_MESSAGE,
} from "@/lib/errores-auth";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

const RESET_REQUEST_MESSAGE =
  "Si el correo está registrado, recibirás un enlace para restablecer tu contraseña.";
const PASSWORD_UPDATED_MESSAGE =
  "Tu contraseña se actualizó. Ya puedes iniciar sesión.";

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
        setError(getAuthErrorMessage(resetError));
        return;
      }

      setMessage(RESET_REQUEST_MESSAGE);
    } catch (submissionError) {
      setError(getAuthErrorMessage(submissionError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="flex min-h-dvh flex-col items-center justify-center gap-6 bg-fondo px-4 py-12 text-texto">
      <Link
        href="/"
        className="text-cuerpo font-semibold text-marca no-underline"
      >
        Sentinels
      </Link>
      <Card className="w-full max-w-md">
        <CardContent className="p-8">
          <div className="grid gap-2">
            <h1 className="text-h1-cuenta font-semibold text-marca">
              Recuperar contraseña
            </h1>
            <p className="text-cuerpo text-texto-suave">
              Ingresa el correo de tu cuenta para recibir un enlace de
              recuperación.
            </p>
          </div>

          <form className="mt-6 grid gap-5" onSubmit={handleSubmit}>
            <div className="grid gap-2">
              <Label htmlFor="correo" className="text-texto-secundario">
                Correo electrónico
              </Label>
              <Input
                id="correo"
                type="email"
                autoComplete="email"
                spellCheck={false}
                className="h-10 text-cuerpo-cuenta"
                onChange={(event) => setEmail(event.target.value)}
                required
                value={email}
              />
            </div>

            {error && (
              <Alert estado="error" role="alert">
                <CircleX aria-hidden />
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}
            {message && (
              <Alert estado="info" role="status">
                <Info aria-hidden />
                <AlertDescription>{message}</AlertDescription>
              </Alert>
            )}

            <Button
              type="submit"
              variant="primario"
              size="cuenta"
              disabled={isSubmitting}
              aria-busy={isSubmitting}
            >
              {isSubmitting && <Loader2 className="animate-spin" aria-hidden />}
              {isSubmitting ? "Enviando enlace…" : "Enviar enlace"}
            </Button>
          </form>

          <p className="mt-6 text-cuerpo">
            <Link href="/entrar" className="font-medium">
              Volver a iniciar sesión
            </Link>
          </p>
        </CardContent>
      </Card>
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
  const weakPasswordMessage = getAuthErrorMessage({ code: "weak_password" });
  const hasWeakPasswordError = error === weakPasswordMessage;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const { error: updateError } =
        await createSupabaseBrowserClient().auth.updateUser({ password });

      if (updateError) {
        setError(getAuthErrorMessage(updateError));
        return;
      }

      setMessage(PASSWORD_UPDATED_MESSAGE);
    } catch (submissionError) {
      setError(getAuthErrorMessage(submissionError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="flex min-h-dvh flex-col items-center justify-center gap-6 bg-fondo px-4 py-12 text-texto">
      <Link
        href="/"
        className="text-cuerpo font-semibold text-marca no-underline"
      >
        Sentinels
      </Link>
      <Card className="w-full max-w-md">
        <CardContent className="p-8">
          <h1 className="text-h1-cuenta font-semibold text-marca">
            Nueva contraseña
          </h1>

          {!isRecoverySession ? (
            <>
              <Alert estado="error" role="alert" className="mt-6">
                <CircleX aria-hidden />
                <AlertDescription>
                  {error || INVALID_RECOVERY_LINK_MESSAGE}
                </AlertDescription>
              </Alert>
              <Button
                asChild
                variant="secundario"
                size="cuenta"
                className="mt-6"
              >
                <Link href="/recuperar">Solicitar otro enlace</Link>
              </Button>
            </>
          ) : (
            <>
              <p className="mt-2 text-cuerpo text-texto-suave">
                Escribe una contraseña nueva para tu cuenta.
              </p>
              <form className="mt-6 grid gap-5" onSubmit={handleSubmit}>
                <div className="grid gap-2">
                  <Label
                    htmlFor="nueva-contrasena"
                    className="text-texto-secundario"
                  >
                    Nueva contraseña
                  </Label>
                  <Input
                    id="nueva-contrasena"
                    type="password"
                    autoComplete="new-password"
                    className="h-10 text-cuerpo-cuenta"
                    aria-invalid={hasWeakPasswordError}
                    aria-describedby={
                      hasWeakPasswordError ? "error-contrasena" : undefined
                    }
                    onChange={(event) => setPassword(event.target.value)}
                    required
                    value={password}
                  />
                  {hasWeakPasswordError && (
                    <p
                      id="error-contrasena"
                      className="flex items-center gap-1.5 text-meta font-medium text-error"
                    >
                      <CircleAlert aria-hidden className="size-3.5" />
                      {error}
                    </p>
                  )}
                </div>

                {error && !hasWeakPasswordError && (
                  <Alert estado="error" role="alert">
                    <CircleX aria-hidden />
                    <AlertDescription>{error}</AlertDescription>
                  </Alert>
                )}
                {message && (
                  <Alert estado="exito" role="status">
                    <CircleCheck aria-hidden />
                    <AlertDescription>{message}</AlertDescription>
                  </Alert>
                )}

                <Button
                  type="submit"
                  variant="primario"
                  size="cuenta"
                  disabled={isSubmitting}
                  aria-busy={isSubmitting}
                >
                  {isSubmitting && (
                    <Loader2 className="animate-spin" aria-hidden />
                  )}
                  {isSubmitting ? "Actualizando…" : "Actualizar contraseña"}
                </Button>
              </form>
            </>
          )}

          <p className="mt-6 text-cuerpo">
            <Link href="/entrar" className="font-medium">
              Ir a iniciar sesión
            </Link>
          </p>
        </CardContent>
      </Card>
    </main>
  );
}
