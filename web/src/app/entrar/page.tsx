import type { Metadata } from "next";
import { AuthForm } from "@/components/auth-form";

export const metadata: Metadata = {
  title: "Iniciar sesión",
  description: "Entra para continuar a tus proyectos.",
};

type EntrarPageProps = {
  searchParams: Promise<{ error?: string; motivo?: string }>;
};

export default async function EntrarPage({ searchParams }: EntrarPageProps) {
  const { error, motivo } = await searchParams;
  const initialError =
    error === "confirmacion"
      ? "El enlace de confirmación no es válido o ya venció. Solicita uno nuevo."
      : undefined;

  // S042-P3 (T02.5): la web manda aquí cuando la sesión vence a media pantalla.
  const initialAviso =
    motivo === "sesion-vencida" ? "Tu sesión venció; inicia sesión de nuevo." : undefined;

  return <AuthForm initialError={initialError} initialAviso={initialAviso} mode="login" />;
}
