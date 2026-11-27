import type { Metadata } from "next";
import { cookies } from "next/headers";
import { PasswordUpdateForm } from "@/components/password-recovery-form";
import {
  getAuthErrorMessage,
  INVALID_RECOVERY_LINK_MESSAGE,
} from "@/lib/errores-auth";
import { createSupabaseServerClient } from "@/lib/supabase/server";

const PASSWORD_RECOVERY_COOKIE = "sentinels-password-recovery";

export const metadata: Metadata = {
  title: "Nueva contraseña",
  description: "Actualiza la contraseña de tu cuenta mediante el enlace de recuperación.",
};

type NuevaContrasenaPageProps = {
  searchParams: Promise<{ error?: string }>;
};

export default async function NuevaContrasenaPage({
  searchParams,
}: NuevaContrasenaPageProps) {
  const { error } = await searchParams;
  const cookieStore = await cookies();
  const hasRecoveryCookie =
    cookieStore.get(PASSWORD_RECOVERY_COOKIE)?.value === "1";

  if (error === "recuperacion" || !hasRecoveryCookie) {
    return (
      <PasswordUpdateForm
        initialError={INVALID_RECOVERY_LINK_MESSAGE}
        isRecoverySession={false}
      />
    );
  }

  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
    error: sessionError,
  } = await supabase.auth.getUser();

  if (!user) {
    return (
      <PasswordUpdateForm
        initialError={INVALID_RECOVERY_LINK_MESSAGE}
        isRecoverySession={false}
      />
    );
  }

  if (sessionError) {
    return (
      <PasswordUpdateForm
        initialError={getAuthErrorMessage(sessionError)}
        isRecoverySession={false}
      />
    );
  }

  return (
    <PasswordUpdateForm
      isRecoverySession
    />
  );
}
