import { apiJson, ErrorApi } from "@/lib/api";
import { esperarServidor } from "@/lib/servidor-dormido";

// Administración (SP9-A04, RF-28): cuota de consultas de IA, reglas activas y proveedor del modelo.
// La API (api/app/rutas/admin.py) responde 403 `sin_permiso` a quien no es administrador; lo que lo
// impone de verdad es la RLS de la base. Aquí nunca se ve ni se escribe una llave: solo el NOMBRE
// del proveedor.

export type ProveedorAdmin = "gemini" | "claude";

export type ConfiguracionAdmin = {
  consultas_ia_por_dia: number;
  reglas_apagadas: string[];
  proveedor: string;
  origen: "administrador" | "entorno";
  actualizado_en: string | null;
  reglas_disponibles: string[];
  proveedores_disponibles: string[];
};

export type EntradaConfiguracion = {
  consultas_ia_por_dia: number;
  reglas_apagadas: string[];
  proveedor: ProveedorAdmin;
};

export type EstadoAdministracion =
  | { tipo: "cargando"; despertando?: boolean }
  | { tipo: "lista"; configuracion: ConfiguracionAdmin }
  | { tipo: "sin-permiso"; mensaje: string }
  | { tipo: "error"; mensaje: string };

export const CONSULTAS_MINIMAS = 0;
export const CONSULTAS_MAXIMAS = 1000;

export const NOMBRE_PROVEEDOR: Record<ProveedorAdmin, string> = {
  gemini: "Google Gemini",
  claude: "Claude Haiku",
};

export const MENSAJE_SIN_PERMISO =
  "Solo una cuenta administradora puede ver y cambiar la configuración.";
export const MENSAJE_ERROR_LECTURA = "No se pudo leer la configuración. Inténtalo de nuevo.";
export const MENSAJE_ERROR_GUARDADO = "No se pudo guardar la configuración. Inténtalo de nuevo.";
export const MENSAJE_CUOTA_INVALIDA = `La cuota debe ser un número entero de ${CONSULTAS_MINIMAS} a ${CONSULTAS_MAXIMAS}.`;

function esListaDeTexto(valor: unknown): valor is string[] {
  return Array.isArray(valor) && valor.every((v) => typeof v === "string");
}

export function esConfiguracionAdmin(valor: unknown): valor is ConfiguracionAdmin {
  if (typeof valor !== "object" || valor === null) return false;
  const v = valor as Record<string, unknown>;
  return (
    typeof v.consultas_ia_por_dia === "number" &&
    Number.isInteger(v.consultas_ia_por_dia) &&
    esListaDeTexto(v.reglas_apagadas) &&
    typeof v.proveedor === "string" &&
    (v.origen === "administrador" || v.origen === "entorno") &&
    (v.actualizado_en === null || v.actualizado_en === undefined || typeof v.actualizado_en === "string") &&
    esListaDeTexto(v.reglas_disponibles) &&
    esListaDeTexto(v.proveedores_disponibles)
  );
}

export function esProveedorAdmin(valor: string): valor is ProveedorAdmin {
  return valor === "gemini" || valor === "claude";
}

/** Nombre para la pantalla; si la API agrega otro proveedor, se muestra tal cual. */
export function nombreProveedor(proveedor: string): string {
  return esProveedorAdmin(proveedor) ? NOMBRE_PROVEEDOR[proveedor] : proveedor;
}

/** El texto del campo de cuota a número; null si no es un entero de 0 a 1000. */
export function leerCuota(texto: string): number | null {
  const limpio = texto.trim();
  if (!/^\d+$/.test(limpio)) return null;
  const numero = Number(limpio);
  return numero >= CONSULTAS_MINIMAS && numero <= CONSULTAS_MAXIMAS ? numero : null;
}

/** Enciende o apaga una regla; la lista queda ordenada y sin repetidos. */
export function alternarRegla(apagadas: string[], regla: string): string[] {
  const conjunto = new Set(apagadas);
  if (conjunto.has(regla)) conjunto.delete(regla);
  else conjunto.add(regla);
  return [...conjunto].sort();
}

export const ADVERTENCIA_CUOTA_CERO =
  "Con 0, nadie podrá usar la IA hasta que vuelvas a subir la cuota.";

/** Lo que cambia respecto a lo guardado, en frases para el diálogo de confirmación. */
export function resumenCambios(antes: ConfiguracionAdmin, despues: EntradaConfiguracion): string[] {
  const cambios: string[] = [];
  if (antes.consultas_ia_por_dia !== despues.consultas_ia_por_dia) {
    cambios.push(
      `Consultas de IA por día: ${antes.consultas_ia_por_dia} → ${despues.consultas_ia_por_dia}.`,
    );
    // S042-P3 (T09.3): dejar la cuota en 0 apaga la IA para todas las cuentas; se advierte antes
    if (despues.consultas_ia_por_dia === 0) cambios.push(ADVERTENCIA_CUOTA_CERO);
  }
  const apagadasAntes = new Set(antes.reglas_apagadas);
  const apagadasDespues = new Set(despues.reglas_apagadas);
  const seApagan = despues.reglas_apagadas.filter((r) => !apagadasAntes.has(r));
  const seEncienden = antes.reglas_apagadas.filter((r) => !apagadasDespues.has(r));
  if (seApagan.length) cambios.push(`Se apagan: ${seApagan.join(", ")}.`);
  if (seEncienden.length) cambios.push(`Se encienden: ${seEncienden.join(", ")}.`);
  if (antes.proveedor !== despues.proveedor) {
    cambios.push(
      `Modelo: ${nombreProveedor(antes.proveedor)} → ${nombreProveedor(despues.proveedor)}. ` +
        "Cada persona tendrá que aceptar otra vez el envío al nuevo proveedor.",
    );
  }
  return cambios;
}

function estadoDeError(error: unknown, mensajePorDefecto: string): EstadoAdministracion {
  if (error instanceof ErrorApi && error.status === 403) {
    return { tipo: "sin-permiso", mensaje: MENSAJE_SIN_PERMISO };
  }
  if (error instanceof ErrorApi && error.message) {
    return { tipo: "error", mensaje: error.message };
  }
  return { tipo: "error", mensaje: mensajePorDefecto };
}

/**
 * S042-P3 (l): si la API está dormida, a los 5 s se llama `alTardar` (la pantalla avisa que el
 * servidor despierta) y a los 90 s se deja de esperar, con su mensaje y «Reintentar».
 */
export async function leerConfiguracion(
  opciones: { alTardar?: () => void } = {},
): Promise<EstadoAdministracion> {
  try {
    const respuesta = await esperarServidor(
      (signal) => apiJson("/admin/configuracion", { signal }),
      opciones,
    );
    if (esConfiguracionAdmin(respuesta)) return { tipo: "lista", configuracion: respuesta };
    return { tipo: "error", mensaje: MENSAJE_ERROR_LECTURA };
  } catch (error) {
    return estadoDeError(error, MENSAJE_ERROR_LECTURA);
  }
}

export async function guardarConfiguracion(
  entrada: EntradaConfiguracion,
): Promise<EstadoAdministracion> {
  try {
    const respuesta = await apiJson("/admin/configuracion", {
      method: "PUT",
      body: JSON.stringify(entrada),
    });
    if (esConfiguracionAdmin(respuesta)) return { tipo: "lista", configuracion: respuesta };
    return { tipo: "error", mensaje: MENSAJE_ERROR_GUARDADO };
  } catch (error) {
    return estadoDeError(error, MENSAJE_ERROR_GUARDADO);
  }
}

/** Para el enlace «Administración» de la barra: false ante cualquier duda (no se muestra). */
export async function esAdministrador(): Promise<boolean> {
  try {
    const respuesta = await apiJson("/admin/sesion");
    return (
      typeof respuesta === "object" &&
      respuesta !== null &&
      (respuesta as { administrador?: unknown }).administrador === true
    );
  } catch {
    return false;
  }
}
