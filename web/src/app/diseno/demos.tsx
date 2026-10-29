"use client";

import { CircleCheck, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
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
