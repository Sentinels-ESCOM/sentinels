import type { ReactNode } from "react";
import {
  Check,
  Circle,
  CircleAlert,
  CircleCheck,
  CircleSlash,
  Clock,
  FileCheck,
  FileMinus,
  FileX,
  LoaderCircle,
  ShieldCheck,
  ShieldOff,
  ShieldQuestion,
} from "lucide-react";
import { cn } from "@/lib/utils";

// Estado de dominio (design/componentes.md § Estado de dominio; sistema.md §7):
// ícono 14 + texto 12/500, sin caja. La forma separa la familia: círculo = análisis,
// escudo = aceptación de IA, archivo = carga.
const ESTADOS = {
  "en-cola": { icono: Clock, clase: "text-texto-terciario", texto: "En cola" },
  analizando: { icono: LoaderCircle, clase: "text-info", texto: "Analizando…", gira: true },
  terminado: { icono: CircleCheck, clase: "text-exito", texto: "Terminado" },
  // Inicio (SP8-A31): textos del diseño de design/pantallas/sp08 §6.
  analizado: { icono: Check, clase: "text-exito", texto: "Analizado" },
  "sin-analizar": { icono: Circle, clase: "text-texto-terciario", texto: "Sin analizar" },
  "con-errores": { icono: CircleAlert, clase: "text-aviso", texto: "Con errores" },
  cancelado: { icono: CircleSlash, clase: "text-texto-terciario", texto: "Cancelado" },
  "sin-aceptar": { icono: ShieldQuestion, clase: "text-texto-terciario", texto: "IA sin aceptar" },
  aceptada: { icono: ShieldCheck, clase: "text-exito", texto: "IA aceptada" },
  revocada: { icono: ShieldOff, clase: "text-texto-terciario", texto: "IA revocada" },
  aceptado: { icono: FileCheck, clase: "text-exito", texto: "Aceptado" },
  "no-analizado": { icono: FileMinus, clase: "text-aviso", texto: "No analizado" },
  rechazado: { icono: FileX, clase: "text-error", texto: "Rechazado" },
} as const;

export type EstadoDominio = keyof typeof ESTADOS;

export function Estado({
  estado,
  detalle,
  texto,
  className,
}: {
  estado: EstadoDominio;
  /** Motivo o fecha, en texto-secundario (p. ej. «logo.png no es .py»). */
  detalle?: ReactNode;
  texto?: string;
  className?: string;
}) {
  const e = ESTADOS[estado];
  const Icono = e.icono;
  return (
    <span className={cn("inline-flex min-h-5 items-center gap-1.5 text-meta font-medium", className)}>
      <span className={cn("inline-flex items-center gap-1.5", e.clase)}>
        <Icono
          aria-hidden
          className={cn("size-3.5 shrink-0 stroke-[1.75]", "gira" in e && e.gira && "motion-safe:animate-spin")}
        />
        {texto ?? e.texto}
      </span>
      {detalle ? <span className="font-normal text-texto-secundario">{detalle}</span> : null}
    </span>
  );
}
