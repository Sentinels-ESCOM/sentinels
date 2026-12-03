'use client';

import { LoaderCircle } from 'lucide-react';
import { useRef, useState } from 'react';
import type { Hallazgo } from '@/lib/tipos-hallazgo';
import { rutaVisible } from '@/lib/tablero';
import { prioridadesExistentes, solicitarResumen, type ResumenDiagnostico } from '@/lib/resumen';
import { BadgeIa } from '@/components/sentinels/badge-ia';
import { BadgeSeveridad, type Severidad } from '@/components/sentinels/badge-severidad';
import { EstadoConsultandoIa, EstadoError } from '@/components/sentinels/indicadores-estado';
import { ConsumoIa } from '@/components/sentinels/consumo-ia';
import { avisarConsultaIa } from '@/lib/cuota-ia';
import { ejecutarConsultaUnaVez } from '@/lib/consulta-ia-segura';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

const SEVERIDAD: Record<Hallazgo['severidad'], Severidad> = {
  crítica: 'critica',
  alta: 'alta',
  media: 'media',
  baja: 'baja',
};

function consumo(tokens: ResumenDiagnostico['tokens']): string {
  if (typeof tokens === 'number') return `${tokens} tokens`;
  const total = tokens.totalTokenCount ?? tokens.total ?? tokens.total_tokens;
  return typeof total === 'number' ? `${total} tokens` : 'No disponible';
}

export function ResumenDiagnostico({
  proyectoId,
  analisisId,
  hallazgos,
  onSeleccionar,
}: {
  proyectoId: string;
  analisisId: string;
  hallazgos: Hallazgo[];
  onSeleccionar: (hallazgo: Hallazgo) => void;
}) {
  const [resumen, setResumen] = useState<ResumenDiagnostico | null>(null);
  const [visible, setVisible] = useState(false);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<import('@/lib/estado-api').EstadoErrorResuelto | null>(null);
  const solicitudEnCurso = useRef(false);

  const pedirResumen = async () => {
    await ejecutarConsultaUnaVez(solicitudEnCurso, async () => {
      setCargando(true);
      setError(null);
      try {
        const resultado = await solicitarResumen(proyectoId, analisisId);
        avisarConsultaIa();
        if (resultado.ok) {
          setResumen(resultado.resumen);
          setVisible(true);
        } else {
          setError(resultado.estadoError);
        }
      } finally {
        setCargando(false);
      }
    });
  };

  const manejarClicBoton = () => {
    // Si ya tenemos el resumen en memoria, solo mostramos u ocultamos sin gastar cuota extra
    if (resumen) {
      setVisible(true);
      return;
    }
    pedirResumen();
  };

  if (!visible || !resumen) {
    return (
      <div className="space-y-3">
        <Button
          type="button"
          variant="secundario"
          onClick={manejarClicBoton}
          disabled={cargando}
          aria-busy={cargando}
        >
          {cargando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
          {cargando ? 'Resumiendo…' : resumen ? 'Mostrar resumen' : 'Generar resumen'}
        </Button>
        <ConsumoIa />
        {cargando ? <EstadoConsultandoIa /> : null}
        {error ? (
          <EstadoError
            error={error}
            proyectoId={proyectoId}
            volver={`/proyectos/${encodeURIComponent(proyectoId)}/analisis`}
            onAccion={pedirResumen}
          />
        ) : null}
      </div>
    );
  }

  const prioridades = prioridadesExistentes(resumen, hallazgos);

  return (
    <Card className="border-dashed border-aviso p-4 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-2">
          <BadgeIa estado="sin-validar" modelo={resumen.modelo} />
          <h2 className="text-h2 font-semibold text-marca">Resumen del diagnóstico</h2>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button type="button" variant="fantasma" size="sm" onClick={() => setVisible(false)}>
            Ocultar resumen
          </Button>
          <Button type="button" variant="secundario" size="sm" onClick={pedirResumen} disabled={cargando} aria-busy={cargando}>
            {cargando ? <LoaderCircle aria-hidden className="motion-safe:animate-spin" /> : null}
            {cargando ? 'Consultando a la IA…' : 'Generar resumen de nuevo'}
          </Button>
          <ConsumoIa className="basis-full sm:text-right" />
        </div>
      </div>

      {cargando ? <EstadoConsultandoIa /> : null}
      {error ? (
        <EstadoError
          error={error}
          proyectoId={proyectoId}
          volver={`/proyectos/${encodeURIComponent(proyectoId)}/analisis`}
          onAccion={pedirResumen}
        />
      ) : null}

      <div className="mt-5 grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
        <div className="min-w-0 space-y-5">
          <p className="whitespace-pre-wrap break-words text-cuerpo">{resumen.resumen}</p>
          <dl className="grid grid-cols-2 gap-4 text-meta sm:grid-cols-3">
            <div>
              <dt className="text-texto-suave">Modelo</dt>
              <dd className="break-words font-mono">{resumen.modelo}</dd>
            </div>
            <div>
              <dt className="text-texto-suave">Versión</dt>
              <dd className="break-words font-mono">{resumen.version}</dd>
            </div>
            <div>
              <dt className="text-texto-suave">Consumo</dt>
              <dd>{consumo(resumen.tokens)}</dd>
            </div>
            <div>
              <dt className="text-texto-suave">Leyó</dt>
              <dd>{hallazgos.length} hallazgos</dd>
            </div>
          </dl>
          <p className="text-meta text-texto-suave">
            Los hallazgos los detectó el motor. El orden y las razones los propuso un modelo
          </p>
        </div>

        <div className="min-w-0">
          <h3 className="mb-3 text-h3 font-semibold text-marca">Atender primero</h3>
          {prioridades.length === 0 ? (
            <p className="text-cuerpo text-texto-suave">No hay hallazgos priorizados disponibles.</p>
          ) : (
            <ol className="space-y-2">
              {prioridades.map(({ prioridad, hallazgo }, indice) => (
                <li key={prioridad.hallazgo_id}>
                  <button
                    type="button"
                    className="flex w-full min-w-0 items-start gap-3 rounded-md border border-borde-control bg-superficie p-3 text-left hover:bg-superficie-suave focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco"
                    onClick={() => onSeleccionar(hallazgo)}
                  >
                    <span className="pt-0.5 font-mono text-meta text-texto-suave">{indice + 1}</span>
                    <span className="min-w-0 space-y-1">
                      <span className="flex flex-wrap items-center gap-2">
                        <BadgeSeveridad nivel={SEVERIDAD[hallazgo.severidad]} />
                        <span className="break-all font-mono text-meta text-marca">
                          {rutaVisible(hallazgo.archivo)}:{hallazgo.linea}
                        </span>
                      </span>
                      <span className="block whitespace-normal break-words text-meta text-texto">{prioridad.razon}</span>
                    </span>
                  </button>
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>
    </Card>
  );
}
