"use client";

import { useState } from "react";
import Link from "next/link";
import { Bot, Gauge, ListChecks, ShieldOff } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Empty } from "@/components/sentinels/empty";
import { EstadoServidorDespertando } from "@/components/sentinels/indicadores-estado";
import {
  alternarRegla,
  CONSULTAS_MAXIMAS,
  CONSULTAS_MINIMAS,
  esProveedorAdmin,
  leerCuota,
  MENSAJE_CUOTA_INVALIDA,
  nombreProveedor,
  resumenCambios,
  type ConfiguracionAdmin,
  type EntradaConfiguracion,
  type EstadoAdministracion,
} from "@/lib/administracion";
import { cn } from "@/lib/utils";

// Página /admin (SP9-A04.3, RF-28). Estados del Sprint 8: cargando, sin permiso, error con
// «Reintentar» y la configuración lista. Guardar siempre pide confirmación antes.

export type ResultadoGuardado = { ok: true } | { ok: false; mensaje: string };

export function PanelAdministracion({
  estado,
  onReintentar,
  onGuardar,
}: {
  estado: EstadoAdministracion;
  onReintentar: () => void;
  onGuardar: (entrada: EntradaConfiguracion) => Promise<ResultadoGuardado>;
}) {
  if (estado.tipo === "cargando") {
    return (
      <div role="status" aria-live="polite" className="space-y-4">
        {estado.despertando ? <EstadoServidorDespertando /> : null}
        <p className="text-meta text-texto-suave">Cargando la configuración…</p>
        <Skeleton className="h-28 w-full" />
        <Skeleton className="h-48 w-full" />
      </div>
    );
  }

  if (estado.tipo === "sin-permiso") {
    return (
      <Empty
        icono={ShieldOff}
        titulo="Sin permiso"
        accion={
          <Button asChild variant="secundario">
            <Link href="/inicio">Volver al inicio</Link>
          </Button>
        }
      >
        {estado.mensaje}
      </Empty>
    );
  }

  if (estado.tipo === "error") {
    return (
      <Alert estado="error" role="alert">
        <AlertDescription className="gap-2">
          <p>{estado.mensaje}</p>
          <Button type="button" variant="secundario" size="sm" onClick={onReintentar}>
            Reintentar
          </Button>
        </AlertDescription>
      </Alert>
    );
  }

  // `key`: si llega otra configuración (al guardar), el formulario arranca de ella.
  return (
    <FormularioAdministracion
      key={`${estado.configuracion.actualizado_en ?? "entorno"}`}
      configuracion={estado.configuracion}
      onGuardar={onGuardar}
    />
  );
}

function FormularioAdministracion({
  configuracion,
  onGuardar,
}: {
  configuracion: ConfiguracionAdmin;
  onGuardar: (entrada: EntradaConfiguracion) => Promise<ResultadoGuardado>;
}) {
  const proveedorInicial = esProveedorAdmin(configuracion.proveedor) ? configuracion.proveedor : "gemini";
  const [cuotaTexto, setCuotaTexto] = useState(String(configuracion.consultas_ia_por_dia));
  const [apagadas, setApagadas] = useState<string[]>([...configuracion.reglas_apagadas].sort());
  const [proveedor, setProveedor] = useState(proveedorInicial);
  const [confirmando, setConfirmando] = useState(false);
  const [guardando, setGuardando] = useState(false);
  const [aviso, setAviso] = useState<{ tipo: "exito" | "error"; texto: string } | null>(null);

  const cuota = leerCuota(cuotaTexto);
  const entrada: EntradaConfiguracion | null =
    cuota === null ? null : { consultas_ia_por_dia: cuota, reglas_apagadas: apagadas, proveedor };
  const cambios = entrada ? resumenCambios(configuracion, entrada) : [];

  async function guardar() {
    if (!entrada || guardando) return;
    setGuardando(true);
    setAviso(null);
    const resultado = await onGuardar(entrada);
    setGuardando(false);
    setConfirmando(false);
    setAviso(
      resultado.ok
        ? { tipo: "exito", texto: "Configuración guardada. Aplica desde el siguiente análisis o consulta." }
        : { tipo: "error", texto: resultado.mensaje },
    );
  }

  return (
    <form
      className="space-y-6"
      onSubmit={(evento) => {
        evento.preventDefault();
        if (entrada && cambios.length) setConfirmando(true);
      }}
    >
      <p className="text-meta text-texto-suave" data-origen={configuracion.origen}>
        {configuracion.origen === "entorno"
          ? "Nadie ha cambiado la configuración: se usan los valores del servidor."
          : `Última modificación: ${configuracion.actualizado_en ?? "sin fecha"}.`}
      </p>

      {aviso ? (
        <Alert estado={aviso.tipo} role={aviso.tipo === "error" ? "alert" : "status"}>
          <AlertDescription>{aviso.texto}</AlertDescription>
        </Alert>
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Gauge aria-hidden className="size-4 stroke-[1.75] text-marca" />
            Cuota de consultas de IA
          </CardTitle>
          <CardDescription>Cuántas consultas al modelo tiene cada cuenta al día.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2">
          <Label htmlFor="cuota-ia">Consultas por día ({CONSULTAS_MINIMAS} a {CONSULTAS_MAXIMAS})</Label>
          <Input
            id="cuota-ia"
            name="consultas_ia_por_dia"
            inputMode="numeric"
            value={cuotaTexto}
            onChange={(e) => setCuotaTexto(e.target.value)}
            aria-invalid={cuota === null}
            aria-describedby={cuota === null ? "cuota-ia-error" : undefined}
            className="max-w-40"
          />
          {cuota === null ? (
            <p id="cuota-ia-error" role="alert" className="text-meta text-error">
              {MENSAJE_CUOTA_INVALIDA}
            </p>
          ) : null}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ListChecks aria-hidden className="size-4 stroke-[1.75] text-marca" />
            Reglas activas
          </CardTitle>
          <CardDescription>
            Una regla apagada deja de evaluarse en el siguiente análisis: no aparece en la lista ni en
            «reglas evaluadas».
          </CardDescription>
        </CardHeader>
        <CardContent>
          <fieldset>
            <legend className="sr-only">Reglas del motor</legend>
            <ul className="grid gap-1 sm:grid-cols-2">
              {configuracion.reglas_disponibles.map((regla) => {
                const id = `regla-${regla.replace(/[^a-z0-9]+/gi, "-")}`;
                const activa = !apagadas.includes(regla);
                return (
                  <li key={regla}>
                    <label
                      htmlFor={id}
                      className="flex min-h-9 cursor-pointer items-center gap-2 rounded-md px-2 text-cuerpo hover:bg-superficie-suave"
                    >
                      <input
                        id={id}
                        type="checkbox"
                        checked={activa}
                        onChange={() => setApagadas((actual) => alternarRegla(actual, regla))}
                        className="size-4 shrink-0 accent-marca focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco"
                      />
                      <span className={cn("min-w-0 break-words", !activa && "text-texto-terciario line-through")}>
                        {regla}
                      </span>
                    </label>
                  </li>
                );
              })}
            </ul>
          </fieldset>
          <p className="mt-2 text-meta text-texto-suave" aria-live="polite">
            {apagadas.length === 0
              ? "Todas las reglas están encendidas."
              : `${apagadas.length} apagada${apagadas.length === 1 ? "" : "s"}.`}
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Bot aria-hidden className="size-4 stroke-[1.75] text-marca" />
            Modelo de IA
          </CardTitle>
          <CardDescription>
            Con qué proveedor se consulta al modelo. Las llaves siguen en el servidor: aquí nunca se ven
            ni se escriben.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <fieldset className="grid gap-2 sm:grid-cols-2">
            <legend className="sr-only">Proveedor del modelo</legend>
            {configuracion.proveedores_disponibles.filter(esProveedorAdmin).map((opcion) => (
              <label
                key={opcion}
                htmlFor={`proveedor-${opcion}`}
                className={cn(
                  "flex min-h-11 cursor-pointer items-center gap-2 rounded-md border border-solid border-borde px-3 text-cuerpo",
                  proveedor === opcion && "border-marca bg-marca-suave",
                )}
              >
                <input
                  id={`proveedor-${opcion}`}
                  type="radio"
                  name="proveedor"
                  value={opcion}
                  checked={proveedor === opcion}
                  onChange={() => setProveedor(opcion)}
                  className="size-4 shrink-0 accent-marca focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco"
                />
                {nombreProveedor(opcion)}
              </label>
            ))}
          </fieldset>
        </CardContent>
      </Card>

      <div className="flex flex-wrap items-center gap-3">
        <Button type="submit" variant="primario" disabled={!entrada || cambios.length === 0 || guardando}>
          Guardar cambios
        </Button>
        {entrada && cambios.length === 0 ? (
          <span className="text-meta text-texto-suave">No hay cambios por guardar.</span>
        ) : null}
      </div>

      <AlertDialog open={confirmando} onOpenChange={(abierto) => !guardando && setConfirmando(abierto)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>¿Guardar la configuración?</AlertDialogTitle>
            <AlertDialogDescription>
              Aplica a todas las cuentas desde el siguiente análisis o consulta.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <ul className="list-disc space-y-1 pl-5 text-cuerpo text-texto">
            {cambios.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
          <AlertDialogFooter>
            <AlertDialogCancel disabled={guardando}>Cancelar</AlertDialogCancel>
            <AlertDialogAction
              disabled={guardando}
              onClick={(evento) => {
                evento.preventDefault();
                void guardar();
              }}
            >
              {guardando ? "Guardando…" : "Sí, guardar"}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </form>
  );
}
