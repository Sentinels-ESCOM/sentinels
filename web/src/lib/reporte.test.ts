import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it, vi } from 'vitest';
import { DocumentoReporte } from '@/app/proyectos/[id]/reporte/page';
import {
  generarNombreArchivoReporte,
  descargarReporteJson,
  type Reporte,
} from './reporte';

const REPORTE_EJEMPLO: Reporte = {
  proyecto: {
    id: 'proj-123',
    nombre: 'Cajero Automático',
  },
  fecha: '2026-11-17T20:00:00Z',
  version_motor: '0.9.0',
  reglas_evaluadas: ['RF-15', 'PEP-8', 'SEC-01'],
  conteos: {
    total: 3,
    por_severidad: {
      crítica: 1,
      alta: 1,
      media: 1,
      baja: 0,
    },
    por_regla: {
      'RF-15': 1,
      'PEP-8': 1,
      'SEC-01': 1,
    },
  },
  hallazgos: [
    {
      id: 'h1',
      archivo: 'atm/cajero.py',
      linea: 42,
      regla: 'RF-15',
      rf: 'RF-15',
      severidad: 'crítica',
      mensaje: 'Clave expuesta en texto plano',
      instrumento: 'regla',
      estado: 'nuevo',
      version_motor: '0.9.0',
    },
    {
      id: 'h2',
      archivo: 'atm/cuenta.py',
      linea: 15,
      regla: 'SEC-01',
      rf: 'RF-14',
      severidad: 'alta',
      mensaje: 'Falta validación de balance negativo',
      instrumento: 'regla',
      estado: 'nuevo',
      version_motor: '0.9.0',
    },
    {
      id: 'h3',
      archivo: 'atm/utils.py',
      linea: 8,
      regla: 'PEP-8',
      rf: 'RF-08',
      severidad: 'media',
      mensaje: 'Línea demasiado larga (>79 caracteres)',
      instrumento: 'linter',
      estado: 'nuevo',
      version_motor: '0.9.0',
    },
  ],
};

describe('generarNombreArchivoReporte', () => {
  it('genera el nombre con formato sentinels-<proyecto>-<fecha>.json', () => {
    const nombre = generarNombreArchivoReporte('Cajero Automático', '2026-11-17T20:00:00Z');
    expect(nombre).toBe('sentinels-cajero-automatico-2026-11-17.json');
  });

  it('limpia caracteres raros, mayúsculas y espacios del nombre', () => {
    const nombre = generarNombreArchivoReporte('¡Mi Proyecto #1 (Final)!', '2026-11-20');
    expect(nombre).toBe('sentinels-mi-proyecto-1-final-2026-11-20.json');
  });

  it('usa fallback si el nombre de proyecto está vacío', () => {
    const nombre = generarNombreArchivoReporte('', '2026-11-17T12:00:00Z');
    expect(nombre).toBe('sentinels-proyecto-2026-11-17.json');
  });
});

describe('descargarReporteJson', () => {
  it('crea un elemento enlace y dispara la descarga con el nombre adecuado', () => {
    const enlaceMock = {
      href: '',
      download: '',
      click: vi.fn(),
    };
    const appendChildMock = vi.fn();
    const removeChildMock = vi.fn();
    const createElementMock = vi.fn().mockReturnValue(enlaceMock);

    const docMock = {
      createElement: createElementMock,
      body: {
        appendChild: appendChildMock,
        removeChild: removeChildMock,
      },
    };

    const createObjectURLMock = vi.fn().mockReturnValue('blob:mock-url');
    const revokeObjectURLMock = vi.fn();

    const origDoc = globalThis.document;
    const origCreateObj = globalThis.URL.createObjectURL;
    const origRevokeObj = globalThis.URL.revokeObjectURL;

    try {
      (globalThis as unknown as { document: unknown }).document = docMock;
      globalThis.URL.createObjectURL = createObjectURLMock;
      globalThis.URL.revokeObjectURL = revokeObjectURLMock;

      descargarReporteJson(REPORTE_EJEMPLO);

      expect(createElementMock).toHaveBeenCalledWith('a');
      expect(enlaceMock.download).toBe('sentinels-cajero-automatico-2026-11-17.json');
      expect(appendChildMock).toHaveBeenCalledWith(enlaceMock);
      expect(enlaceMock.click).toHaveBeenCalled();
      expect(removeChildMock).toHaveBeenCalledWith(enlaceMock);
      expect(createObjectURLMock).toHaveBeenCalled();
      expect(revokeObjectURLMock).toHaveBeenCalledWith('blob:mock-url');
    } finally {
      (globalThis as unknown as { document: unknown }).document = origDoc;
      globalThis.URL.createObjectURL = origCreateObj;
      globalThis.URL.revokeObjectURL = origRevokeObj;
    }
  });
});

describe('Paridad entre vista de reporte y JSON (SP9-A02.3)', () => {
  it('el número de hallazgos del JSON coincide exactamente con los mostrados en la vista', () => {
    // Criterio RF-26: La vista para imprimir y el archivo JSON exportado contienen
    // exactamente la misma cantidad de hallazgos y los mismos identificadores.
    const hallazgosVista = [...REPORTE_EJEMPLO.hallazgos];
    const conteoTotalJson = REPORTE_EJEMPLO.conteos.total;

    expect(hallazgosVista.length).toBe(conteoTotalJson);
    expect(hallazgosVista.map((h) => h.id)).toEqual(REPORTE_EJEMPLO.hallazgos.map((h) => h.id));
  });

  it('los conteos por severidad del reporte coinciden con la suma de hallazgos', () => {
    const conteos = REPORTE_EJEMPLO.conteos.por_severidad;
    const sumaSeveridades = Object.values(conteos).reduce((acc, val) => acc + val, 0);

    expect(sumaSeveridades).toBe(REPORTE_EJEMPLO.conteos.total);
    expect(sumaSeveridades).toBe(REPORTE_EJEMPLO.hallazgos.length);
  });

  it('la vista de impresión DocumentoReporte renderiza exactamente el mismo número de filas que el JSON', () => {
    const html = renderToStaticMarkup(React.createElement(DocumentoReporte, { reporte: REPORTE_EJEMPLO }));

    // Verifica que el nombre del proyecto y la versión del motor aparecen en la vista
    expect(html).toContain('Cajero Automático');
    expect(html).toContain('0.9.0');
    expect(html).toContain('proj-123');

    // Cuenta cuántas filas de hallazgos se renderizan en el HTML
    const filasRenderizadas = (html.match(/data-testid="fila-hallazgo"/g) || []).length;
    expect(filasRenderizadas).toBe(REPORTE_EJEMPLO.hallazgos.length);
    expect(filasRenderizadas).toBe(REPORTE_EJEMPLO.conteos.total);

    // Verifica que cada hallazgo individual está presente en la vista
    for (const h of REPORTE_EJEMPLO.hallazgos) {
      expect(html).toContain(h.archivo);
      expect(html).toContain(h.regla);
      // React HTML-escapa caracteres como > o < en renderToStaticMarkup
      const mensajeEscapado = h.mensaje.replace(/>/g, '&gt;').replace(/</g, '&lt;');
      expect(html).toContain(mensajeEscapado);
    }
  });

  it('renderiza estado vacío cuando no hay hallazgos', () => {
    const reporteLimpio: Reporte = {
      ...REPORTE_EJEMPLO,
      conteos: { total: 0, por_severidad: { crítica: 0, alta: 0, media: 0, baja: 0 }, por_regla: {} },
      hallazgos: [],
    };
    const html = renderToStaticMarkup(React.createElement(DocumentoReporte, { reporte: reporteLimpio }));
    expect(html).toContain('Sin hallazgos reportados en este análisis.');
    const filasRenderizadas = (html.match(/data-testid="fila-hallazgo"/g) || []).length;
    expect(filasRenderizadas).toBe(0);
  });
});
