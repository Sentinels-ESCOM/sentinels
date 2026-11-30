import { apiJson } from '@/lib/api';

// Contrato de reporte para RF-26 (SP9-A02). Cumple con api/app/reporte.schema.json.
export interface HallazgoReporte {
  id: string;
  archivo: string;
  linea: number;
  regla: string;
  rf: string;
  severidad: 'crítica' | 'alta' | 'media' | 'baja' | string;
  mensaje: string;
  instrumento: string;
  estado: string;
  version_motor: string;
}

export interface ConteosReporte {
  total: number;
  por_severidad: Record<string, number>;
  por_regla: Record<string, number>;
}

export interface ProyectoReporte {
  id: string;
  nombre: string;
}

export interface Reporte {
  proyecto: ProyectoReporte;
  fecha: string;
  version_motor: string;
  reglas_evaluadas: string[];
  conteos: ConteosReporte;
  hallazgos: HallazgoReporte[];
}

/** Genera el nombre del archivo de exportación: `sentinels-<proyecto>-<fecha>.json` (SP9-A02.2) */
export function generarNombreArchivoReporte(nombreProyecto: string, fechaIso: string): string {
  const slug =
    (nombreProyecto || 'proyecto')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-z0-9_-]+/g, '-')
      .replace(/^-+|-+$/g, '') || 'proyecto';
  const fecha = (fechaIso || new Date().toISOString()).split('T')[0];
  return `sentinels-${slug}-${fecha}.json`;
}

/** Descarga los datos como un archivo JSON en el navegador */
export function descargarJson(datos: unknown, nombreArchivo: string): void {
  const json = JSON.stringify(datos, null, 2);
  const blob = new Blob([json], { type: 'application/json;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const enlace = document.createElement('a');
  enlace.href = url;
  enlace.download = nombreArchivo;
  document.body.appendChild(enlace);
  enlace.click();
  document.body.removeChild(enlace);
  URL.revokeObjectURL(url);
}

/** Descarga el reporte completo de Sentinels en formato JSON */
export function descargarReporteJson(reporte: Reporte, nombreProyecto?: string): void {
  const nombre = generarNombreArchivoReporte(nombreProyecto ?? reporte.proyecto.nombre, reporte.fecha);
  descargarJson(reporte, nombre);
}

/** Obtiene el reporte en formato JSON desde la API */
export async function obtenerReporte(
  proyectoId: string,
  analisisId: string,
  opciones?: { signal?: AbortSignal },
): Promise<Reporte> {
  return (await apiJson(`/proyectos/${proyectoId}/analisis/${analisisId}/reporte`, opciones)) as Reporte;
}
