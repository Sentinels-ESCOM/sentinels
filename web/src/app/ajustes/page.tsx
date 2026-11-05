'use client';

// Ajustes (SP5-A17.1, cierra H7; SP7-A08: Integración y comparativa de modelos Claude/Gemini).
// El selector de tema se conserva en localStorage (sentinels-tema).
// Procedimiento secreto de activación: 5 clics consecutivos en el encabezado "Ajustes".
// Totalmente oculto e invisible para usuarios normales sin formulario ni texto visible.

import { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { useTheme } from 'next-themes';
import { Bot, Monitor, Moon, Sparkles, Sun, type LucideIcon } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';
import { PaginaApp } from '@/components/sentinels/pagina-app';
import {
  activarModoPremium,
  desactivarModoPremium,
  esModoPremium,
  guardarModeloPreferido,
  obtenerModeloPreferido,
  OPCIONES_MODELO_IA,
  type ModeloIa,
} from '@/lib/modelo-preferido';
import { cn } from '@/lib/utils';

const OPCIONES_TEMA: { valor: string; etiqueta: string; descripcion: string; icono: LucideIcon }[] = [
  { valor: 'light', etiqueta: 'Claro', descripcion: 'Fondo claro siempre.', icono: Sun },
  { valor: 'dark', etiqueta: 'Oscuro', descripcion: 'Fondo oscuro siempre.', icono: Moon },
  {
    valor: 'system',
    etiqueta: 'Sistema',
    descripcion: 'Sigue la preferencia del sistema operativo.',
    icono: Monitor,
  },
];

export default function AjustesPage() {
  const { theme, resolvedTheme, setTheme } = useTheme();
  const [montado, setMontado] = useState(false);
  const [esPremium, setEsPremium] = useState(false);
  const [modeloPreferido, setModeloPreferido] = useState<ModeloIa>('gemini');
  const [notificacion, setNotificacion] = useState<string | null>(null);

  // Easter egg: 5 clics seguidos en el título "Ajustes" para desbloquear/bloquear
  const clicsTituloRef = useRef(0);
  const timerClicsRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    setMontado(true);
    setEsPremium(esModoPremium());
    setModeloPreferido(obtenerModeloPreferido());
  }, []);

  const temaElegido = montado ? (theme ?? 'system') : null;

  function manejarClickTitulo() {
    clicsTituloRef.current += 1;
    if (timerClicsRef.current) clearTimeout(timerClicsRef.current);

    timerClicsRef.current = setTimeout(() => {
      clicsTituloRef.current = 0;
    }, 2500);

    if (clicsTituloRef.current >= 5) {
      clicsTituloRef.current = 0;
      if (esPremium) {
        desactivarModoPremium();
        setEsPremium(false);
        setModeloPreferido('gemini');
        setNotificacion('Modo estándar restablecido.');
      } else {
        activarModoPremium();
        setEsPremium(true);
        setNotificacion('✨ Procedimiento secreto completado. Motor alternativo de IA disponible.');
      }
    }
  }

  function cambiarModelo(nuevo: ModeloIa) {
    setModeloPreferido(nuevo);
    guardarModeloPreferido(nuevo);
  }

  function bloquearPremium() {
    desactivarModoPremium();
    setEsPremium(false);
    setModeloPreferido('gemini');
    setNotificacion('Modo estándar restablecido.');
  }

  return (
    <div className="min-h-screen bg-fondo font-sans text-texto">
      <PaginaApp ancho="lista">
        <div className="border-b border-borde pb-4">
          <Link href="/proyectos" className="text-meta font-medium text-marca hover:text-marca-hover">
            ← Volver a proyectos
          </Link>
          <div className="mt-2 flex items-center gap-2">
            <h1
              onClick={manejarClickTitulo}
              title="Ajustes"
              className="cursor-default select-none text-h1 font-bold text-marca transition-transform active:scale-[0.99]"
            >
              Ajustes
            </h1>
            {montado && esPremium ? (
              <span className="inline-flex items-center gap-1 rounded-sm border border-solid border-acento-fuerte bg-acento-suave px-2 py-0.5 text-meta font-medium text-acento-fuerte">
                <Sparkles aria-hidden className="size-3.5" />
                <span>Laboratorio Pro</span>
              </span>
            ) : null}
          </div>
          <p className="text-meta text-texto-suave">Preferencias de esta cuenta en este navegador</p>
        </div>

        {notificacion ? (
          <Alert estado="info" className="my-4" aria-live="polite">
            <AlertDescription className="flex items-center justify-between gap-2">
              <span>{notificacion}</span>
              <button
                type="button"
                onClick={() => setNotificacion(null)}
                className="text-meta underline hover:text-marca"
              >
                Cerrar
              </button>
            </AlertDescription>
          </Alert>
        ) : null}

        <div className="space-y-6 pt-4">
          {/* Card Tema */}
          <Card>
            <CardHeader>
              <CardTitle>Tema</CardTitle>
            </CardHeader>
            <CardContent>
              <fieldset className="space-y-3">
                <legend className="mb-3 text-cuerpo text-texto-suave">
                  Elige cómo se ve Sentinels. La elección se guarda en este navegador.
                </legend>
                <div className="grid gap-3 sm:grid-cols-3">
                  {OPCIONES_TEMA.map(({ valor, etiqueta, descripcion, icono: Icono }) => {
                    const activo = temaElegido === valor;
                    return (
                      <label
                        key={valor}
                        className={cn(
                          'flex cursor-pointer flex-col gap-1 rounded-md border p-4 transition-colors',
                          'has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-foco',
                          activo
                            ? 'border-marca bg-superficie-suave ring-1 ring-marca'
                            : 'border-borde-control hover:bg-superficie-suave',
                        )}
                      >
                        <input
                          type="radio"
                          name="tema"
                          value={valor}
                          checked={activo}
                          onChange={() => setTheme(valor)}
                          className="sr-only"
                        />
                        <span className="flex items-center gap-2 text-cuerpo font-semibold text-texto">
                          <Icono aria-hidden className="size-4 stroke-[1.75]" />
                          {etiqueta}
                        </span>
                        <span className="text-meta text-texto-suave">{descripcion}</span>
                      </label>
                    );
                  })}
                </div>
              </fieldset>
              <p className="mt-4 text-meta text-texto-suave" aria-live="polite">
                {montado
                  ? `Tema en uso: ${resolvedTheme === 'dark' ? 'oscuro' : 'claro'}${
                      theme === 'system' ? ' (del sistema)' : ''
                    }.`
                  : 'Leyendo el tema guardado…'}
              </p>
            </CardContent>
          </Card>

          {/* Card Laboratorio de Modelos IA (Solo visible si esPremium) */}
          {montado && esPremium ? (
            <Card className="border-acento-fuerte/40">
              <CardHeader className="flex flex-row items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2">
                    <Bot aria-hidden className="size-5 text-marca" />
                    <span>Motor de Inteligencia Artificial</span>
                  </CardTitle>
                  <CardDescription className="mt-1">
                    Configura qué modelo procesa explicaciones y correcciones automáticas.
                  </CardDescription>
                </div>
                <span className="rounded-sm bg-acento-suave px-2 py-0.5 text-meta font-medium text-acento-fuerte">
                  Acceso Especial
                </span>
              </CardHeader>
              <CardContent>
                <fieldset className="space-y-3">
                  <legend className="mb-3 text-cuerpo text-texto-suave">
                    La preferencia se envía mediante la cabecera HTTP <code className="font-mono text-codigo">X-Modelo-Preferido</code> sin modificar la base de datos.
                  </legend>
                  <div className="grid gap-3 sm:grid-cols-2">
                    {OPCIONES_MODELO_IA.map(({ valor, etiqueta, descripcion, badge, modeloApi }) => {
                      const activo = modeloPreferido === valor;
                      return (
                        <label
                          key={valor}
                          className={cn(
                            'flex cursor-pointer flex-col justify-between gap-3 rounded-md border p-4 transition-colors',
                            'has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-foco',
                            activo
                              ? 'border-marca bg-superficie-suave ring-1 ring-marca'
                              : 'border-borde-control hover:bg-superficie-suave',
                          )}
                        >
                          <div className="space-y-1">
                            <div className="flex items-center justify-between gap-2">
                              <span className="text-cuerpo font-semibold text-texto">
                                {etiqueta}
                              </span>
                              <span className="rounded-xs bg-superficie px-1.5 py-0.5 text-codigo text-texto-terciario ring-1 ring-borde">
                                {badge}
                              </span>
                            </div>
                            <p className="text-meta text-texto-suave">{descripcion}</p>
                          </div>
                          <div className="flex items-center justify-between border-t border-borde pt-2 text-codigo text-texto-terciario">
                            <span>Modelo:</span>
                            <code className="font-mono text-marca">{modeloApi}</code>
                          </div>
                          <input
                            type="radio"
                            name="modelo-ia"
                            value={valor}
                            checked={activo}
                            onChange={() => cambiarModelo(valor)}
                            className="sr-only"
                          />
                        </label>
                      );
                    })}
                  </div>
                </fieldset>

                <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-borde pt-3 text-meta text-texto-suave">
                  <p aria-live="polite">
                    Motor seleccionado:{' '}
                    <strong className="text-texto">
                      {modeloPreferido === 'claude'
                        ? 'Anthropic Claude (claude-haiku-4-5-20251001)'
                        : 'Google Gemini (gemini-1.5-flash)'}
                    </strong>
                  </p>
                  <Button
                    type="button"
                    variant="fantasma"
                    size="sm"
                    onClick={bloquearPremium}
                    className="text-meta text-texto-suave hover:text-error"
                  >
                    Desactivar modo Premium
                  </Button>
                </div>
              </CardContent>
            </Card>
          ) : null}
        </div>
      </PaginaApp>
    </div>
  );
}
