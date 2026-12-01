import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import { getSupabasePublicConfig } from "@/lib/supabase/config";

export async function middleware(request: NextRequest) {
  let response = NextResponse.next({ request });
  const { url, anonKey } = getSupabasePublicConfig();
  const supabase = createServerClient(url, anonKey, {
    cookies: {
      getAll() {
        return request.cookies.getAll();
      },
      setAll(cookiesToSet) {
        cookiesToSet.forEach(({ name, value }) => {
          request.cookies.set(name, value);
        });
        response = NextResponse.next({ request });
        cookiesToSet.forEach(({ name, value, options }) => {
          response.cookies.set(name, value, options);
        });
      },
    },
  });

  const {
    data: { user },
  } = await supabase.auth.getUser();

  const esPortada = request.nextUrl.pathname === "/";

  if (!user) {
    if (esPortada) {
      response.headers.set("Cache-Control", "private, no-store, max-age=0");
      return response;
    }
    const redirectResponse = NextResponse.redirect(new URL("/entrar", request.url));
    response.cookies.getAll().forEach((cookie) => {
      redirectResponse.cookies.set(cookie);
    });
    redirectResponse.headers.set("Cache-Control", "private, no-store, max-age=0");
    return redirectResponse;
  }

  // SP10-A17.2 (PA-036.6): En la portada (/), la sesión renovada se guarda y redirige a /inicio
  // asegurando que las cookies refrescadas por Supabase se envíen en la respuesta para no perderse al recargar.
  if (esPortada) {
    const redirectResponse = NextResponse.redirect(new URL("/inicio", request.url));
    response.cookies.getAll().forEach((cookie) => {
      redirectResponse.cookies.set(cookie);
    });
    redirectResponse.headers.set("Cache-Control", "private, no-store, max-age=0");
    return redirectResponse;
  }

  response.headers.set("Cache-Control", "private, no-store, max-age=0");
  return response;
}

export const config = {
  // S042-P3: /admin también exige sesión desde el servidor (antes solo lo cuidaba el cliente).
  matcher: [
    "/",
    "/inicio/:path*",
    "/proyectos/:path*",
    "/ajustes/:path*",
    "/admin/:path*",
    "/github/:path*",
  ],
};
