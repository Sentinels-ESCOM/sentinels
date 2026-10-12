import { NextResponse, type NextRequest } from "next/server";
import { createSupabaseServerClient } from "@/lib/supabase/server";

const PASSWORD_RECOVERY_COOKIE = "sentinels-password-recovery";

function safeRedirectPath(path: string | null, origin: string) {
  if (!path?.startsWith("/") || path.startsWith("//")) {
    return "/proyectos";
  }

  const destination = new URL(path, origin);
  return destination.origin === origin ? destination.pathname + destination.search : "/proyectos";
}

function isPasswordRecoveryDestination(request: NextRequest) {
  const destination = safeRedirectPath(
    request.nextUrl.searchParams.get("next"),
    request.nextUrl.origin,
  );
  return new URL(destination, request.nextUrl.origin).pathname === "/nueva-contrasena";
}

export async function GET(request: NextRequest) {
  const isPasswordRecovery = isPasswordRecoveryDestination(request);
  const code = request.nextUrl.searchParams.get("code");

  if (!code) {
    const destination = isPasswordRecovery
      ? "/nueva-contrasena?error=recuperacion"
      : "/entrar?error=confirmacion";
    return NextResponse.redirect(new URL(destination, request.url));
  }

  const supabase = await createSupabaseServerClient();
  let isPasswordRecoveryEvent = false;
  const {
    data: { subscription },
  } = supabase.auth.onAuthStateChange((event) => {
    if (event === "PASSWORD_RECOVERY") {
      isPasswordRecoveryEvent = true;
    }
  });
  const { error } = await supabase.auth
    .exchangeCodeForSession(code)
    .finally(() => subscription.unsubscribe());

  if (error || (isPasswordRecovery && !isPasswordRecoveryEvent)) {
    const destination = isPasswordRecovery
      ? "/nueva-contrasena?error=recuperacion"
      : "/entrar?error=confirmacion";
    return NextResponse.redirect(new URL(destination, request.url));
  }

  const destination = safeRedirectPath(
    request.nextUrl.searchParams.get("next"),
    request.nextUrl.origin,
  );
  const response = NextResponse.redirect(new URL(destination, request.url));

  if (isPasswordRecovery) {
    response.cookies.set(PASSWORD_RECOVERY_COOKIE, "1", {
      httpOnly: true,
      maxAge: 10 * 60,
      path: "/nueva-contrasena",
      sameSite: "lax",
      secure: request.nextUrl.protocol === "https:",
    });
  }

  return response;
}
