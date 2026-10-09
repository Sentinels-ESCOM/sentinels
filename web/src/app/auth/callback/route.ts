import { NextResponse, type NextRequest } from "next/server";
import { createSupabaseServerClient } from "@/lib/supabase/server";

function safeRedirectPath(path: string | null, origin: string) {
  if (!path?.startsWith("/") || path.startsWith("//")) {
    return "/proyectos";
  }

  const destination = new URL(path, origin);
  return destination.origin === origin ? destination.pathname + destination.search : "/proyectos";
}

export async function GET(request: NextRequest) {
  const code = request.nextUrl.searchParams.get("code");

  if (!code) {
    return NextResponse.redirect(new URL("/entrar?error=confirmacion", request.url));
  }

  const supabase = await createSupabaseServerClient();
  const { error } = await supabase.auth.exchangeCodeForSession(code);

  if (error) {
    return NextResponse.redirect(new URL("/entrar?error=confirmacion", request.url));
  }

  const destination = safeRedirectPath(
    request.nextUrl.searchParams.get("next"),
    request.nextUrl.origin,
  );
  return NextResponse.redirect(new URL(destination, request.url));
}
