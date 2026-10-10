declare const process: {
  env: {
    NEXT_PUBLIC_API_URL?: string;
  };
};

/**
 * Cliente HTTP unificado para el contrato de API de Sentinels (Sprint 3)
 */
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function api<T = unknown>(ruta: string, opciones: RequestInit = {}): Promise<T> {
  const url = `${API_URL}${ruta.startsWith('/') ? ruta : `/${ruta}`}`;
  const token = typeof window !== 'undefined' ? localStorage.getItem('supabase_token') : null;

  const headers = new Headers(opciones.headers || {});
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  // Si no es FormData, fijar application/json
  if (!(opciones.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const respuesta = await fetch(url, {
    ...opciones,
    headers,
  });

  if (respuesta.status === 204) {
    return {} as T;
  }

  const datos = (await respuesta.json().catch(() => null)) as { detail?: string } | null;

  if (!respuesta.ok) {
    if (respuesta.status === 401) {
      throw new Error('Tu sesión ha expirado; por favor inicia sesión nuevamente');
    }
    if (respuesta.status === 403) {
      throw new Error(datos?.detail || 'Para usar la IA primero acepta el envío al proveedor.');
    }
    if (respuesta.status === 404) {
      throw new Error(datos?.detail || 'No encontramos ese proyecto.');
    }
    if (respuesta.status === 422) {
      throw new Error(datos?.detail || 'Los datos enviados no son válidos.');
    }
    if (respuesta.status === 429) {
      throw new Error(datos?.detail || 'Llegaste al límite de hoy; intenta mañana.');
    }
    if (respuesta.status === 503) {
      throw new Error(datos?.detail || 'El servicio externo no respondió; lo demás sigue funcionando.');
    }
    throw new Error(datos?.detail || `Error en el servidor (${respuesta.status})`);
  }

  return datos as T;
}