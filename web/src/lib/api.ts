import { createSupabaseBrowserClient } from "@/lib/supabase/client";

export async function apiFetch(path: string, init: RequestInit = {}) {
  if (!path.startsWith("/")) {
    throw new Error("La ruta de la API debe comenzar con '/'.");
  }

  const apiUrl = process.env.NEXT_PUBLIC_API_URL;
  if (!apiUrl) {
    throw new Error("Configura NEXT_PUBLIC_API_URL para consumir la API.");
  }

  const {
    data: { session },
    error,
  } = await createSupabaseBrowserClient().auth.getSession();

  if (error) {
    throw new Error(`No se pudo obtener la sesión de Supabase: ${error.message}`);
  }
  if (!session) {
    throw new Error("Se requiere una sesión para llamar a la API.");
  }

  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${session.access_token}`);

  return fetch(new URL(path, apiUrl), { ...init, headers });
}
