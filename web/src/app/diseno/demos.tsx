"use client";

import type { ReactNode } from "react";
import { CircleCheck, Trash2 } from "lucide-react";
import { toast } from "sonner";
import {
  EstadoCarga,
  EstadoConsultandoIa,
  EstadoEntornoAislado,
  EstadoError,
  EstadoIntentandoConectar,
  EstadoProcesando,
  EstadoServidorDespertando,
} from "@/components/sentinels/indicadores-estado";
import { Estado } from "@/components/sentinels/estado";
import { Button } from "@/components/ui/button";
import { resolverEstadoError, type CodigoEstadoApi, type EstadoErrorResuelto } from "@/lib/estado-api";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

// Piezas del muestrario que necesitan el cliente: los diálogos se abren de verdad y
// los toasts salen por Sonner. Datos ficticios (proyecto control-escolar).

export function DemoBorrarProyecto() {
  return (
    <AlertDialog>
      <AlertDialogTrigger asChild>
        <Button variant="destructivo">
          <Trash2 aria-hidden />
          Borrar proyecto
        </Button>
      </AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>¿Borrar «control-escolar»?</AlertDialogTitle>
          <AlertDialogDescription>
            Se borran el proyecto, su código cargado y sus 3 análisis con 47 hallazgos. No se puede deshacer.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter className="mt-2">
          <AlertDialogCancel>Cancelar</AlertDialogCancel>
          <AlertDialogAction variant="destructivo">Borrar proyecto</AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}

const DATOS_ACEPTACION: [string, string][] = [
  ["Proveedor", "Google · Gemini 3.5 Flash-Lite"],
  ["Uso de datos", "La capa gratuita puede usarlos para mejorar sus modelos"],
  ["Secretos", "Se enmascaran antes de enviar (RN-10)"],
  ["Alcance", "Solo fragmentos de funciones con hallazgos"],
];

export function DemoAceptacionIa() {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="secundario">Abrir aceptación de IA</Button>
      </DialogTrigger>
      <DialogContent showCloseButton={false}>
        <DialogHeader>
          <DialogTitle>¿Enviar fragmentos de tu código a Gemini?</DialogTitle>
          <DialogDescription>
            Para explicar un hallazgo, Sentinels envía al proveedor solo la función afectada. Lo aceptas una vez por proyecto.
          </DialogDescription>
        </DialogHeader>
        <dl className="m-0 grid grid-cols-[112px_minmax(0,1fr)] gap-x-4 gap-y-2 text-cuerpo">
          {DATOS_ACEPTACION.map(([termino, valor]) => (
            <div key={termino} className="contents">
              <dt className="text-texto-terciario">{termino}</dt>
              <dd className="m-0 text-texto">{valor}</dd>
            </div>
          ))}
        </dl>
        <DialogFooter className="mt-2">
          {/* «Usar solo análisis estático» recibe el foco inicial: es la opción que no envía nada. */}
          <DialogClose asChild>
            <Button variant="secundario" autoFocus>
              Usar solo análisis estático
            </Button>
          </DialogClose>
          <DialogClose asChild>
            <Button variant="primario">Aceptar y explicar</Button>
          </DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

export function DemoToasts() {
  return (
    <div className="flex flex-wrap gap-2">
      <Button variant="secundario" size="sm" onClick={() => toast.success("Análisis terminado: 14 hallazgos")}>
        <CircleCheck aria-hidden />
        Mostrar «Análisis terminado»
      </Button>
      <Button variant="secundario" size="sm" onClick={() => toast("Proyecto borrado")}>
        Mostrar «Proyecto borrado»
      </Button>
    </div>
  );
}

const CODIGOS_ESTADO: { codigo: CodigoEstadoApi; titulo: string; detail?: string }[] = [
  { codigo: "sin_sesion", titulo: "Sin sesión" },
  { codigo: "sin_permiso", titulo: "Sin permiso" },
  { codigo: "no_encontrado", titulo: "No encontrado" },
  { codigo: "entrada_invalida", titulo: "Entrada inválida", detail: "El archivo no es .py." },
  { codigo: "sin_aceptacion", titulo: "Sin aceptación" },
  { codigo: "sin_cuota", titulo: "Sin cuota" },
  { codigo: "ia_no_responde", titulo: "La IA no respondió" },
  { codigo: "entorno_no_disponible", titulo: "Entorno no disponible" },
  { codigo: "tiempo_agotado", titulo: "Tiempo agotado" },
  { codigo: "error_interno", titulo: "Error interno" },
];

const SERVICIO_SIN_ENTORNO = {
  motor: "0.1.0",
  ia: { proveedor: "gemini", modelo: "gemini-flash" },
  entornoAislado: false,
};

function muestraError(codigo: CodigoEstadoApi): EstadoErrorResuelto {
  const codigoCompleto =
    CODIGOS_ESTADO.find((estado) => estado.codigo === codigo);
  return resolverEstadoError({
    codigo,
    ...(codigoCompleto?.detail ? { detail: codigoCompleto.detail } : {}),
  });
}

function MuestraEstado({
  id,
  titulo,
  children,
}: {
  id: string;
  titulo: string;
  children: ReactNode;
}) {
  return (
    <article id={id} className="min-w-0 scroll-mt-6 rounded-lg border border-borde bg-superficie p-4">
      <h3 className="mb-3 text-h3 font-semibold text-texto">{titulo}</h3>
      <div
        className="min-w-0"
        onClick={(event) => {
          if (event.target instanceof Element && event.target.closest("a")) {
            event.preventDefault();
          }
        }}
      >
        {children}
      </div>
    </article>
  );
}

export function DemoEstadosSp8() {
  return (
    <div className="grid min-w-0 gap-4">
      <p className="text-cuerpo text-texto-secundario">
        Muestrario de diseño con datos de ejemplo; las acciones no llaman a la API ni navegan.
      </p>

      <div className="grid min-w-0 gap-4 md:grid-cols-2">
        <MuestraEstado id="estado-cargando" titulo="Cargando">
          <EstadoCarga />
        </MuestraEstado>
        <MuestraEstado id="estado-consultando-ia" titulo="Consultando a la IA">
          <EstadoConsultandoIa />
        </MuestraEstado>
        {(
          [
            ["subiendo", "Subiendo"],
            ["revisando", "Revisando el archivo"],
            ["analizando", "Analizando N archivos"],
            ["listo", "Listo"],
          ] as const
        ).map(([etapa, titulo]) => (
          <MuestraEstado key={etapa} id={`estado-procesando-${etapa}`} titulo={`Procesando · ${titulo}`}>
            {etapa === "analizando" ? (
              <p className="mb-3">
                <Estado estado="analizando" texto="Análisis en curso" />
              </p>
            ) : null}
            <EstadoProcesando etapa={etapa} totalArchivos={12} />
          </MuestraEstado>
        ))}
        <MuestraEstado id="estado-intentando-conectar" titulo="Intentando conectar">
          <EstadoIntentandoConectar intento={2} totalIntentos={3} />
        </MuestraEstado>
        <MuestraEstado id="estado-sin-respuesta" titulo="No se conectó">
          <EstadoError
            error={resolverEstadoError({ codigo: "sin_respuesta" })}
            onAccion={() => {}}
          />
        </MuestraEstado>
        <MuestraEstado id="estado-servidor-despertando" titulo="Servidor despertando">
          <EstadoServidorDespertando />
        </MuestraEstado>
        <MuestraEstado id="estado-entorno-no-disponible" titulo="Entorno aislado no disponible">
          <EstadoEntornoAislado servicio={SERVICIO_SIN_ENTORNO} />
        </MuestraEstado>
      </div>

      <div className="grid min-w-0 gap-4 md:grid-cols-2">
        {CODIGOS_ESTADO.map(({ codigo, titulo }) => (
          <MuestraEstado key={codigo} id={`estado-${codigo}`} titulo={titulo}>
            <EstadoError
              error={muestraError(codigo)}
              onAccion={() => {}}
            />
            {codigo === "sin_aceptacion" ? (
              <Button
                type="button"
                variant="secundario"
                size="sm"
                className="mt-2"
                onClick={() => {}}
              >
                Revisar y aceptar
              </Button>
            ) : null}
          </MuestraEstado>
        ))}
      </div>
    </div>
  );
}
