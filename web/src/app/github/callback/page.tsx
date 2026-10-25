'use client';

// Regreso de GitHub después de instalar la app (SP5-A11, ADR-0010 paso 3). GitHub agrega
// `code`, `installation_id` y `state` a esta dirección; la web los manda tal cual a
// `POST /github/conexion` y la API valida el `state`, cambia el `code` y descarta el token.
// Aquí no se guarda nada de eso: al terminar se reemplaza la dirección para que no quede en
// el historial.

import { Suspense, useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Card, CardContent } from '@/components/ui/card';
import {
  CLAVE_PROYECTO_RETORNO,
  conectarGithub,
  leerParametrosRegreso,
  rutaRetorno,
} from '@/lib/github';

function leerRetorno(): string {
  try {
    const guardada = sessionStorage.getItem(CLAVE_PROYECTO_RETORNO);
    sessionStorage.removeItem(CLAVE_PROYECTO_RETORNO);
    return rutaRetorno(guardada);
  } catch {
    return '/proyectos';
  }
}

function RegresoGithub() {
  const router = useRouter();
  const params = useSearchParams();
  const [error, setError] = useState<string | null>(null);
  const [retorno, setRetorno] = useState('/proyectos');
  const enviado = useRef(false);

  useEffect(() => {
    // En desarrollo React monta dos veces: el `code` de GitHub solo sirve una vez
    if (enviado.current) return;
    enviado.current = true;

    const destino = leerRetorno();
    setRetorno(destino);
    const parametros = leerParametrosRegreso(new URLSearchParams(params.toString()));
    if (!parametros) {
      setError('GitHub no completó la conexión (se canceló o faltan datos). Inténtalo de nuevo desde tu proyecto.');
      return;
    }
    conectarGithub(parametros)
      .then(() => router.replace(destino))
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'No se pudo conectar GitHub.');
      });
  }, [params, router]);

  return (
    <Card className="mx-auto max-w-lg">
      <CardContent className="space-y-4 p-6">
        <h1 className="text-h2 font-bold text-marca">Conectar GitHub</h1>
        {error ? (
          <>
            <Alert estado="error">
              <AlertDescription>{error}</AlertDescription>
            </Alert>
            <Link href={retorno} className="text-cuerpo font-semibold text-marca hover:text-marca-hover">
              ← Volver
            </Link>
          </>
        ) : (
          <p className="text-cuerpo text-texto-suave" aria-live="polite">
            Terminando la conexión con GitHub…
          </p>
        )}
      </CardContent>
    </Card>
  );
}

export default function GithubCallbackPage() {
  return (
    <div className="min-h-screen bg-fondo p-6 font-sans text-texto sm:p-10">
      <Suspense
        fallback={<p className="text-center text-cuerpo text-texto-suave">Terminando la conexión con GitHub…</p>}
      >
        <RegresoGithub />
      </Suspense>
    </div>
  );
}
