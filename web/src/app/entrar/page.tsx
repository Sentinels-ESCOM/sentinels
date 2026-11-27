import type { Metadata } from "next";
import { AuthForm } from "@/components/auth-form";

export const metadata: Metadata = {
  title: "Iniciar sesión",
  description: "Entra para continuar a tus proyectos.",
};

type EntrarPageProps = {
  searchParams: Promise<{ error?: string }>;
};

export default async function EntrarPage({ searchParams }: EntrarPageProps) {
  const { error } = await searchParams;
  const initialError =
    error === "confirmacion"
      ? "El enlace de confirmación no es válido o ya venció. Solicita uno nuevo."
      : undefined;

  return <AuthForm initialError={initialError} mode="login" />;
}
