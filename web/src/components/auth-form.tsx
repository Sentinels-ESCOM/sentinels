"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

type AuthFormProps = {
  mode: "register" | "login";
  initialError?: string;
};

function getAuthErrorMessage(error: unknown) {
  if (typeof error === "object" && error !== null && "code" in error) {
    if (error.code === "invalid_credentials") {
      return "Correo o contraseña incorrectos, intenta de nuevo.";
    }

    if (error.code === "weak_password") {
      return "La contraseña no cumple los requisitos mínimos de seguridad.";
    }
  }

  return "No se pudo completar la solicitud.";
}

export function AuthForm({ mode, initialError }: AuthFormProps) {
  const router = useRouter();
  const isRegister = mode === "register";
  const [email, setEmail] = useState("");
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
      const supabase = createSupabaseBrowserClient();

      if (isRegister) {
        const { data, error: signUpError } = await supabase.auth.signUp({
          email,
          password,
          options: {
            emailRedirectTo: `${window.location.origin}/auth/callback?next=/proyectos`,
          },
        });

        if (signUpError) {
          throw signUpError;
        }

        if (data.session) {
          router.replace("/proyectos");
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

      router.replace("/proyectos");
      router.refresh();
    } catch (submissionError) {
      setError(getAuthErrorMessage(submissionError));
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
          {isRegister ? "Crear cuenta" : "Iniciar sesión"}
        </h1>
        <p className="mt-2 text-sm text-texto-suave">
          {isRegister
            ? "Regístrate con tu correo y una contraseña."
            : "Entra para continuar a tus proyectos."}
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

          <label className="block text-sm font-medium text-texto">
            Contraseña
            <input
              autoComplete={isRegister ? "new-password" : "current-password"}
              className="mt-2 w-full rounded-lg border border-borde bg-superficie px-3 py-2.5 text-texto outline-none focus:border-acento focus:ring-2 focus:ring-acento"
              onChange={(event) => setPassword(event.target.value)}
              required
              type="password"
              value={password}
            />
          </label>

          {error && (
            <p className="rounded-lg border border-critica bg-superficie-suave px-3 py-2 text-sm text-critica" role="alert">
              {error}
            </p>
          )}
          {message && (
            <p className="rounded-lg border border-acento bg-acento-suave px-3 py-2 text-sm text-marca" role="status">
              {message}
            </p>
          )}

          <button
            className="w-full rounded-lg bg-acento px-4 py-2.5 font-semibold text-marca transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento hover:brightness-95 disabled:cursor-not-allowed disabled:opacity-60"
            disabled={isSubmitting}
            type="submit"
          >
            {isSubmitting
              ? "Procesando…"
              : isRegister
                ? "Crear cuenta"
                : "Entrar"}
          </button>
        </form>

        {!isRegister && (
          <p className="mt-4 text-sm">
            <Link
              className="font-medium text-marca underline underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
              href="/recuperar"
            >
              ¿Olvidaste tu contraseña?
            </Link>
          </p>
        )}

        <p className="mt-6 text-sm text-texto-suave">
          {isRegister ? "¿Ya tienes cuenta? " : "¿Aún no tienes cuenta? "}
          <Link
            className="font-medium text-marca underline underline-offset-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-acento"
            href={isRegister ? "/entrar" : "/registro"}
          >
            {isRegister ? "Inicia sesión" : "Regístrate"}
          </Link>
        </p>
      </section>
    </main>
  );
}
