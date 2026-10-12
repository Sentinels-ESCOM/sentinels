import { cookies } from "next/headers";
import { PasswordUpdateForm } from "@/components/password-recovery-form";
import { createSupabaseServerClient } from "@/lib/supabase/server";

const PASSWORD_RECOVERY_COOKIE = "sentinels-password-recovery";
const INVALID_RECOVERY_LINK_MESSAGE =
  "El enlace para restablecer la contraseña no es válido, ya venció o ya fue utilizado. Solicita uno nuevo.";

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
        initialError="No se pudo completar la solicitud."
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
