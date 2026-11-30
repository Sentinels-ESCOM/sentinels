import type { Metadata } from "next";
import { AuthForm } from "@/components/auth-form";

export const metadata: Metadata = {
  title: "Crear cuenta",
  description: "Regístrate con tu correo y una contraseña.",
};

export default function RegistroPage() {
  return <AuthForm mode="register" />;
}
