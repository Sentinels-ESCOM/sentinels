import { beforeEach, describe, expect, it, vi } from 'vitest';
import { ErrorApi } from '@/lib/api';
import type { Hallazgo } from '@/lib/tipos-hallazgo';
import { prioridadesExistentes, solicitarResumen } from '@/lib/resumen';

const apiMock = vi.hoisted(() => ({
  calls: [] as Array<[string, RequestInit | undefined]>,
  implementation: async (...args: [string, RequestInit | undefined]): Promise<unknown> => {
    void args;
    return undefined;
  },
}));

vi.mock('@/lib/api', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/lib/api')>()),
  apiJson: (path: string, init?: RequestInit) => {
    apiMock.calls.push([path, init]);
    return apiMock.implementation(path, init);
  },
}));

const hallazgo: Hallazgo = {
  id: 'h-1', archivo: 'src/main.py', linea: 12, regla: 'ruff N802', rf: 'RF-07', severidad: 'alta',
  mensaje: 'Nombre incorrecto.', instrumento: { nombre: 'ruff', version: '0.14.0' },
  estado: 'detectado por regla', version_motor: '1.0.0',
};

const bueno = { resumen: 'Revisa primero las funciones públicas.', prioridad: [{ hallazgo_id: 'h-1', razon: 'Impacta la interfaz y requiere atención prioritaria porque la razón completa debe conservarse.' }], modelo: 'gemini-flash', version: '1.0', tokens: { totalTokenCount: 42 } };

describe('solicitarResumen', () => {
  beforeEach(() => {
    apiMock.calls = [];
    apiMock.implementation = async () => undefined;
  });

  it('devuelve el resumen y llama al endpoint de A06', async () => {
    apiMock.implementation = async () => bueno;
    await expect(solicitarResumen('p 1', 'a/1')).resolves.toEqual({ ok: true, resumen: bueno });
    expect(apiMock.calls).toEqual([
      ['/proyectos/p%201/analisis/a%2F1/resumen', { method: 'POST' }],
    ]);
  });

  it.each([
    [403, 'Para usar la IA primero acepta el envío al proveedor.', 'sin_aceptacion'],
    [429, 'Llegaste al límite de hoy; intenta mañana.', 'sin_cuota'],
    [503, 'El servicio externo no respondió; lo demás sigue funcionando.', 'error_interno'],
  ])('conserva el mensaje del servidor para %i', async (status, detail, codigo) => {
    apiMock.implementation = async () => {
      throw new ErrorApi(detail, status);
    };
    expect(await solicitarResumen('p-1', 'a-1')).toEqual({
      ok: false,
      status,
      detail,
      estadoError: { codigo, mensajeRespaldo: detail },
    });
  });

  it('informa que la API no está disponible sin datos simulados', async () => {
    apiMock.implementation = async () => {
      throw new ErrorApi(
        'No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.',
        null,
      );
    };
    expect(await solicitarResumen('p-1', 'a-1')).toEqual({
      ok: false, status: null,
      detail: 'No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.',
      estadoError: {
        codigo: 'sin_respuesta',
        mensajeRespaldo: 'No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.',
      },
    });
  });
});

describe('prioridadesExistentes', () => {
  it('omite hallazgos desconocidos y conserva el orden', () => {
    const resumen = { ...bueno, prioridad: [{ hallazgo_id: 'no-existe', razon: 'No debe romper la vista.' }, ...bueno.prioridad] };
    expect(prioridadesExistentes(resumen, [hallazgo])).toEqual([{ prioridad: bueno.prioridad[0], hallazgo }]);
  });
});
