import { useEffect } from "react";
import Link from "next/link";
import {
  AlertCircle,
  Check,
  Circle,
  LoaderCircle,
  Moon,
  PackageX,
  Wifi,
  WifiOff,
} from "lucide-react";
import { Estado } from "@/components/sentinels/estado";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { textoSinCuota, ultimaCuotaConocida } from "@/lib/cuota-ia";
import { enlaceParaResolver, TEXTO_ACEPTACION_POR_PROYECTO } from "@/lib/explicaciones";
import type { EstadoServicio } from "@/lib/estado-servicio";
import { TEXTO_DESPERTANDO } from "@/lib/servidor-dormido";
import { registrarAvisoDePantalla } from "@/lib/estado-despertando";
import type { CodigoEstadoResuelto, EstadoErrorResuelto } from "@/lib/estado-api";

const MENSAJE_SIN_RESPUESTA =
  "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.";

const MENSAJES: Record<
  | "sin_sesion"
  | "sin_permiso"
  | "no_encontrado"
  | "entrada_invalida"
  | "sin_aceptacion"
  | "sin_cuota"
  | "ia_no_responde"
  | "entorno_no_disponible"
  | "tiempo_agotado"
  | "error_interno",
  { texto: string; forma: "aviso" | "error" | "neutro"; accion?: string }
> = {
  sin_sesion: {
    texto: "Tu sesión terminó. Inicia sesión de nuevo para continuar.",
    forma: "aviso",
    accion: "Iniciar sesión",
  },
  sin_permiso: {
    texto: "No tienes permiso para ver esto. Pídele acceso a quien lo compartió.",
    forma: "neutro",
  },
  no_encontrado: {
    texto: "Esto ya no existe; puede que se haya borrado.",
    forma: "neutro",
    accion: "Volver a Proyectos",
  },
  entrada_invalida: {
    texto: "Lo que enviaste no se puede analizar.",
    forma: "error",
  },
  sin_aceptacion: {
    texto:
      "Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.",
    forma: "aviso",
    accion: "Revisar y aceptar",
  },
  sin_cuota: {
    // El texto real sale de textoSinCuota() con el límite de GET /cuota (ver textoPara).
    texto: textoSinCuota(),
    forma: "neutro",
  },
  ia_no_responde: {
    texto:
      "El proveedor del modelo no contestó. Inténtalo de nuevo en unos minutos; lo que detectó el motor sigue disponible.",
    forma: "error",
    accion: "Reintentar",
  },
  entorno_no_disponible: {
    texto:
      "Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí.",
    forma: "aviso",
  },
  tiempo_agotado: {
    texto: "Tardó más de lo permitido y se detuvo. Prueba con un archivo más pequeño o inténtalo de nuevo.",
    forma: "error",
    accion: "Reintentar",
  },
  error_interno: {
    texto: "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.",
    forma: "error",
    accion: "Reintentar",
  },
};

function formaPara(codigo: CodigoEstadoResuelto): "aviso" | "error" | "neutro" {
  if (codigo === "sin_respuesta") return "error";
  if (codigo in MENSAJES) return MENSAJES[codigo as keyof typeof MENSAJES].forma;
  return "error";
}

function textoPara(error: EstadoErrorResuelto): string {
  if (error.codigo === "sin_respuesta") return MENSAJE_SIN_RESPUESTA;
  // S042-P3 (T09.7): el límite que ya leyó el encabezado; si no se conoce, el texto va sin número.
  if (error.codigo === "sin_cuota") return textoSinCuota(ultimaCuotaConocida()?.limite);
  if (error.codigo === "entrada_invalida" && error.mensajeRespaldo) {
    return `Lo que enviaste no se puede analizar: ${error.mensajeRespaldo}`;
  }
  if (error.codigo === "error_interno" && error.mensajeRespaldo) return error.mensajeRespaldo;
  if (error.codigo in MENSAJES) return MENSAJES[error.codigo as keyof typeof MENSAJES].texto;
  return error.mensajeRespaldo ?? MENSAJES.error_interno.texto;
}

function accionPara(error: EstadoErrorResuelto): string | undefined {
  return error.codigo in MENSAJES
    ? MENSAJES[error.codigo as keyof typeof MENSAJES].accion
    : error.codigo === "sin_respuesta"
      ? "Reintentar"
      : undefined;
}

export function EstadoCarga() {
  return (
    <div className="grid gap-3" role="status" aria-live="polite">
      <div className="rounded-md border border-borde bg-superficie px-4 py-3">
        <Estado estado="analizando" texto="Cargando…" />
      </div>
      <Skeleton className="h-3 w-[90%]" />
      <Skeleton className="h-3 w-[70%]" />
      <Skeleton className="h-3 w-[80%]" />
    </div>
  );
}

export function EstadoProcesando({
  etapa,
  totalArchivos,
}: {
  etapa: "subiendo" | "revisando" | "analizando" | "listo";
  /** null mientras no se sabe cuántos son (SP8-A18: el número sale de los archivos reales). */
  totalArchivos: number | null;
}) {
  const indiceActivo = { subiendo: 0, revisando: 1, analizando: 2, listo: 3 }[etapa];
  const nombres = [
    "Subiendo",
    "Revisando el archivo",
    totalArchivos === null
      ? "Analizando los archivos"
      : `Analizando ${totalArchivos} ${totalArchivos === 1 ? "archivo" : "archivos"}`,
    "Listo",
  ];

  return (
    <div className="grid gap-3" role="status" aria-live="polite">
      <ol className="grid grid-cols-4">
        {nombres.map((nombre, indice) => {
          const completo = indice < indiceActivo || etapa === "listo";
          const activo = indice === indiceActivo && etapa !== "listo";
          return (
            <li
              key={nombre}
              className={`grid min-w-0 justify-items-start gap-1 pr-2 text-meta ${
                activo ? "font-semibold text-texto" : "text-texto-secundario"
              }`}
              aria-current={activo ? "step" : undefined}
            >
              <span
                className={`grid size-[22px] place-items-center rounded-full border ${
                  completo
                    ? "border-exito bg-exito text-superficie"
                    : activo
                      ? "border-marca text-marca"
                      : "border-borde-control bg-superficie text-texto-terciario"
                }`}
                aria-hidden="true"
              >
                {completo ? (
                  <Check className="size-3" />
                ) : activo ? (
                  <LoaderCircle className="size-4 motion-safe:animate-spin" />
                ) : (
                  indice + 1
                )}
              </span>
              <span>{nombre}</span>
            </li>
          );
        })}
      </ol>
      <p className="text-meta text-texto-secundario">
        Etapa {indiceActivo + 1} de 4{etapa === "listo" ? "" : " · puede tardar unos segundos"}
      </p>
    </div>
  );
}

export function EstadoConsultandoIa() {
  return (
    <Alert estado="info" role="status" aria-live="polite" className="border-borde bg-superficie">
      <LoaderCircle aria-hidden className="motion-safe:animate-spin" />
      <AlertDescription>
        <p>
          <BadgeIa estado="sin-validar" textoEstado="" /> <strong>Consultando a la IA…</strong>
        </p>
        <p>Puede tardar hasta un minuto. Mientras tanto puedes seguir revisando lo que detectó el motor.</p>
      </AlertDescription>
    </Alert>
  );
}

export function EstadoIntentandoConectar({
  intento,
  totalIntentos,
}: {
  intento: number;
  totalIntentos: number;
}) {
  return (
    <Alert estado="aviso" role="status" aria-live="polite">
      <Wifi aria-hidden />
      <AlertDescription>
        <strong>Se está intentando conectar con el servicio…</strong>
        <span>Intento {intento} de {totalIntentos}</span>
      </AlertDescription>
    </Alert>
  );
}

export function EstadoServidorDespertando() {
  // S043-P3: esta pantalla ya avisa; el aviso global se calla para que no salgan dos.
  useEffect(() => registrarAvisoDePantalla(), []);
  return (
    <Alert estado="aviso" role="status" aria-live="polite">
      <Moon aria-hidden />
      <AlertDescription>{TEXTO_DESPERTANDO}</AlertDescription>
    </Alert>
  );
}

export function EstadoError({
  error,
  onAccion,
  proyectoId,
  volver,
}: {
  error: EstadoErrorResuelto;
  onAccion?: () => void;
  proyectoId?: string;
  volver?: string;
}) {
  const forma = formaPara(error.codigo);
  const mensaje = textoPara(error);
  const accion = accionPara(error);
  const enlaceAceptacion =
    error.codigo === "sin_aceptacion" && proyectoId
      ? enlaceParaResolver(403, proyectoId, volver)
      : null;

  return (
    <div className="grid justify-items-start gap-2">
      <Alert
        estado={forma === "neutro" ? "info" : forma}
        role={forma === "error" ? "alert" : "status"}
        aria-live={forma === "error" ? "assertive" : "polite"}
        className={forma === "neutro" ? "border-borde-control bg-superficie-suave" : undefined}
      >
        {forma === "neutro" ? (
          <Circle aria-hidden />
        ) : forma === "aviso" ? (
          <AlertCircle aria-hidden />
        ) : error.codigo === "sin_respuesta" ? (
          <WifiOff aria-hidden />
        ) : error.codigo === "entorno_no_disponible" ? (
          <PackageX aria-hidden />
        ) : (
          <AlertCircle aria-hidden />
        )}
        <AlertDescription>
          {error.codigo === "sin_aceptacion" ? (
            <>
              <p>{mensaje}</p>
              <p>{TEXTO_ACEPTACION_POR_PROYECTO}</p>
              {enlaceAceptacion ? (
                <Button asChild variant="secundario" size="sm">
                  <Link href={enlaceAceptacion.href}>Revisar y aceptar</Link>
                </Button>
              ) : null}
            </>
          ) : error.codigo === "sin_sesion" ? (
            <>
              <p>{mensaje}</p>
              <Button asChild variant="secundario" size="sm">
                <Link href="/entrar">{accion}</Link>
              </Button>
            </>
          ) : error.codigo === "no_encontrado" ? (
            <>
              <p>{mensaje}</p>
              <Button asChild variant="secundario" size="sm">
                <Link href="/proyectos">{accion}</Link>
              </Button>
            </>
          ) : error.codigo === "entrada_invalida" && error.mensajeRespaldo ? (
            <>
              <strong>Lo que enviaste no se puede analizar:</strong>
              <span>{error.mensajeRespaldo}</span>
            </>
          ) : (
            mensaje
          )}
        </AlertDescription>
      </Alert>
      {accion === "Reintentar" && onAccion ? (
        <Button type="button" variant="secundario" size="sm" onClick={onAccion}>
          {accion}
        </Button>
      ) : null}
    </div>
  );
}

export function EstadoEntornoAislado({ servicio }: { servicio: EstadoServicio | null }) {
  if (!servicio || servicio.entornoAislado) return null;
  return <EstadoError error={{ codigo: "entorno_no_disponible", mensajeRespaldo: null }} />;
}
