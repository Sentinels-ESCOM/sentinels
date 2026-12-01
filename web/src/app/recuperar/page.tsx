import type { Metadata } from "next";
import { PasswordRecoveryRequestForm } from "@/components/password-recovery-form";

export const metadata: Metadata = {
  title: "Recuperar contraseña",
  description: "Ingresa el correo de tu cuenta para recibir un enlace de recuperación.",
};

export default function RecuperarPage() {
  return <PasswordRecoveryRequestForm />;
}
