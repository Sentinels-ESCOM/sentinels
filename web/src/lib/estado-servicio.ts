import { fetchConLimite } from "@/lib/limite-api";

// Estado del servicio para el inicio y el pie (SP8-A31, S033-P3). Sale de GET /health de la API,
// que es público, no toca Supabase ni el modelo y no trae ninguna llave. La versión del motor
// nunca se teclea en la web: si la API no responde, no se muestra.

export type EstadoServicio = {
  motor: string;
  ia: { proveedor: string; modelo: string };
  entornoAislado: boolean;
};

export function leerEstadoServicio(cuerpo: unknown): EstadoServicio | null {
  if (typeof cuerpo !== "object" || cuerpo === null) return null;
  const c = cuerpo as Record<string, unknown>;
  const ia = c.ia as Record<string, unknown> | undefined;
  if (
    typeof c.motor !== "string" ||
    typeof ia !== "object" ||
    ia === null ||
    typeof ia.proveedor !== "string" ||
    typeof ia.modelo !== "string" ||
    typeof c.entorno_aislado !== "boolean"
  ) {
    return null;
  }
  return { motor: c.motor, ia: { proveedor: ia.proveedor, modelo: ia.modelo }, entornoAislado: c.entorno_aislado };
}

export async function consultarEstadoServicio(signal?: AbortSignal): Promise<EstadoServicio | null> {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL;
  if (!apiUrl) return null;
  try {
    // S043-P3: /health también tiene límite (20 s) y un reintento, y despierta el aviso global.
    const respuesta = await fetchConLimite(new URL("/health", apiUrl), { signal });
    if (!respuesta.ok) return null;
    return leerEstadoServicio(await respuesta.json());
  } catch {
    return null;
  }
}

/** La versión de la web sale de package.json (next.config.ts la pasa como variable pública). */
export const VERSION_WEB = process.env.NEXT_PUBLIC_VERSION_WEB ?? null;
