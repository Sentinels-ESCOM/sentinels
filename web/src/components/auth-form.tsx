"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { CircleAlert, CircleCheck, CircleX, Loader2 } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { getAuthErrorMessage } from "@/lib/errores-auth";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

type AuthFormProps = {
  mode: "register" | "login";
  initialError?: string;
  /** Aviso informativo sobre el formulario (p. ej. «Tu sesión venció»); se quita al enviar. */
  initialAviso?: string;
};

export function AuthForm({ mode, initialError, initialAviso }: AuthFormProps) {
  const router = useRouter();
  const isRegister = mode === "register";
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(initialError ?? "");
  const [message, setMessage] = useState("");
  const [aviso, setAviso] = useState(initialAviso ?? "");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const weakPasswordMessage = getAuthErrorMessage({ code: "weak_password" });
  const hasWeakPasswordError = error === weakPasswordMessage;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setAviso("");
    setIsSubmitting(true);

    try {
      const supabase = createSupabaseBrowserClient();

      if (isRegister) {
        const { data, error: signUpError } = await supabase.auth.signUp({
          email,
          password,
          options: {
            emailRedirectTo: `${window.location.origin}/auth/callback?next=/inicio`,
          },
        });

        if (signUpError) {
          throw signUpError;
        }

        if (data.session) {
          router.replace("/inicio");
          router.refresh();
          return;
        }

        setMessage(
          "Registro recibido. Revisa tu correo para confirmar la cuenta; después podrás iniciar sesión.",
        );
        return;
      }

      const { error: signInError } = await supabase.auth.signInWithPassword({
        email,
        password,
      });

      if (signInError) {
        throw signInError;
      }

      router.replace("/inicio");
      router.refresh();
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
              {isRegister ? "Crear cuenta" : "Iniciar sesión"}
            </h1>
            <p className="text-cuerpo text-texto-suave">
              {isRegister
                ? "Regístrate con tu correo y una contraseña."
                : "Entra para continuar a tus proyectos."}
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

            <div className="grid gap-2">
              <Label htmlFor="contrasena" className="text-texto-secundario">
                Contraseña
              </Label>
              <Input
                id="contrasena"
                type="password"
                autoComplete={isRegister ? "new-password" : "current-password"}
                className="h-10 text-cuerpo-cuenta"
                aria-invalid={isRegister && hasWeakPasswordError}
                aria-describedby={
                  isRegister && hasWeakPasswordError
                    ? "error-contrasena"
                    : undefined
                }
                onChange={(event) => setPassword(event.target.value)}
                required
                value={password}
              />
              {isRegister && hasWeakPasswordError && (
                <p
                  id="error-contrasena"
                  className="flex items-center gap-1.5 text-meta font-medium text-error"
                >
                  <CircleAlert aria-hidden className="size-3.5" />
                  {error}
                </p>
              )}
            </div>

            {aviso && !error && (
              <Alert estado="aviso" role="status">
                <CircleAlert aria-hidden />
                <AlertDescription>{aviso}</AlertDescription>
              </Alert>
            )}
            {error && !(isRegister && hasWeakPasswordError) && (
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
              {isSubmitting && <Loader2 className="animate-spin" aria-hidden />}
              {isSubmitting
                ? isRegister
                  ? "Creando cuenta…"
                  : "Entrando…"
                : isRegister
                  ? "Crear cuenta"
                  : "Entrar"}
            </Button>
          </form>

          {!isRegister && (
            <p className="mt-4 text-cuerpo">
              <Link href="/recuperar" className="font-medium">
                ¿Olvidaste tu contraseña?
              </Link>
            </p>
          )}

          <p className="mt-6 text-cuerpo text-texto-suave">
            {isRegister ? "¿Ya tienes cuenta? " : "¿Aún no tienes cuenta? "}
            <Link
              href={isRegister ? "/entrar" : "/registro"}
              className="font-medium"
            >
              {isRegister ? "Inicia sesión" : "Regístrate"}
            </Link>
          </p>
        </CardContent>
      </Card>
    </main>
  );
}
