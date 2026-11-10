/**
 * Gestión de la preferencia de modelo de IA (Sprint 7 - SP7-A08).
 * Permite seleccionar entre Gemini (estándar) y Claude (premium / experimental)
 * sin modificar el esquema de base de datos ni exponer secretos.
 * Se almacena en localStorage del navegador y se envía a la API vía X-Modelo-Preferido.
 */

export const CLAVE_LOCAL_STORAGE_MODELO = "sentinels-modelo-ia";
export const CLAVE_LOCAL_STORAGE_PREMIUM = "sentinels-premium-unlocked";
export const CODIGO_ACCESO_PREMIUM = "SENTINEL-PRO";

export type ModeloIa = "gemini" | "claude";

export const OPCIONES_MODELO_IA: {
  valor: ModeloIa;
  etiqueta: string;
  descripcion: string;
  badge: string;
  modeloApi: string;
}[] = [
  {
    valor: "gemini",
    etiqueta: "Google Gemini (Estándar)",
    descripcion: "Modelo base de análisis rápido y eficiente.",
    badge: "Predeterminado",
    modeloApi: "gemini-1.5-flash",
  },
  {
    valor: "claude",
    etiqueta: "Anthropic Claude (Premium)",
    descripcion: "Modelo Haiku 5.5 ultrarrápido y económico, con alta precisión analítica.",
    badge: "Laboratorio Pro (Haiku 3.5)",
    modeloApi: "claude-3-5-haiku-20241022",
  },
];

function obtenerAlmacenamiento(): Storage | null {
  try {
    if (typeof window !== "undefined" && window.localStorage) {
      return window.localStorage;
    }
    if (typeof globalThis !== "undefined" && (globalThis as unknown as { localStorage?: Storage }).localStorage) {
      return (globalThis as unknown as { localStorage: Storage }).localStorage;
    }
  } catch {
    return null;
  }
  return null;
}

export function esModoPremium(): boolean {
  const storage = obtenerAlmacenamiento();
  if (!storage) return false;
  try {
    return storage.getItem(CLAVE_LOCAL_STORAGE_PREMIUM) === "true";
  } catch {
    return false;
  }
}

export function activarModoPremium(): void {
  const storage = obtenerAlmacenamiento();
  if (!storage) return;
  try {
    storage.setItem(CLAVE_LOCAL_STORAGE_PREMIUM, "true");
  } catch {
    // ignorar fallo de almacenamiento
  }
}

export function desactivarModoPremium(): void {
  const storage = obtenerAlmacenamiento();
  if (!storage) return;
  try {
    storage.removeItem(CLAVE_LOCAL_STORAGE_PREMIUM);
    storage.removeItem(CLAVE_LOCAL_STORAGE_MODELO);
  } catch {
    // ignorar fallo de almacenamiento
  }
}

export function obtenerModeloPreferido(): ModeloIa {
  const storage = obtenerAlmacenamiento();
  if (!storage) return "gemini";
  try {
    const valor = storage.getItem(CLAVE_LOCAL_STORAGE_MODELO);
    if (valor === "claude" || valor === "gemini") {
      return valor;
    }
  } catch {
    // ignorar
  }
  return "gemini";
}

export function guardarModeloPreferido(modelo: ModeloIa): void {
  const storage = obtenerAlmacenamiento();
  if (!storage) return;
  try {
    storage.setItem(CLAVE_LOCAL_STORAGE_MODELO, modelo);
  } catch {
    // ignorar
  }
}
