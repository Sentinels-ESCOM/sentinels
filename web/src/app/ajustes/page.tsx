'use client';

// Ajustes (SP5-A17.1, cierra H7): el selector de tema que antes solo vivía en /diseno.
// next-themes guarda la elección en localStorage (sentinels-tema, ver proveedor-tema.tsx),
// así que se conserva al recargar. Con tokens de globals.css; sin colores a mano ni `dark:`.

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useTheme } from 'next-themes';
import { Monitor, Moon, Sun, type LucideIcon } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { PaginaApp } from '@/components/sentinels/pagina-app';
import { cn } from '@/lib/utils';

const OPCIONES: { valor: string; etiqueta: string; descripcion: string; icono: LucideIcon }[] = [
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
  // El tema elegido solo se conoce en el cliente: antes de montar no se marca ninguna opción,
  // así el HTML del servidor y el del cliente coinciden.
  const [montado, setMontado] = useState(false);
  useEffect(() => setMontado(true), []);

  const elegido = montado ? (theme ?? 'system') : null;

  return (
    <div className="min-h-screen bg-fondo font-sans text-texto">
      <PaginaApp ancho="lista">
        <div className="border-b border-borde pb-4">
          <Link href="/proyectos" className="text-meta font-medium text-marca hover:text-marca-hover">
            ← Volver a proyectos
          </Link>
          <h1 className="mt-2 text-h1 font-bold text-marca">Ajustes</h1>
          <p className="text-meta text-texto-suave">Preferencias de esta cuenta en este navegador</p>
        </div>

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
                {OPCIONES.map(({ valor, etiqueta, descripcion, icono: Icono }) => {
                  const activo = elegido === valor;
                  return (
                    <label
                      key={valor}
                      className={cn(
                        'flex cursor-pointer flex-col gap-1 rounded-md border p-4 transition-colors',
                        'has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-foco',
                        activo
                          ? 'border-marca bg-superficie-suave'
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
      </PaginaApp>
    </div>
  );
}
