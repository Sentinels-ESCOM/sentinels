"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { ChevronDown, LogOut, Settings, ShieldCheck } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { MenuSesionTelefono, NavegacionSesion } from "@/components/sentinels/navegacion-sesion";

// Barra superior (design/componentes.md § Barra superior; sistema.md §11): 48 px,
// petróleo en los dos modos (`--barra-fondo`). El borde inferior en modo oscuro es
// el único uso de la variante de modo en el sistema: separa la barra del lienzo
// oscuro (1.56:1).
export type Miga = { texto: string; href?: string };

const focoBarra = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--barra-foco)";

export const MENU_CUENTA = {
  titulo: "Sesión iniciada como",
  ajustes: "Ajustes",
  salir: "Salir",
} as const;

export function ContenidoMenuCuenta({ correo, onSalir }: { correo: string; onSalir?: () => void }) {
  return (
    <>
      <DropdownMenuLabel className="text-meta font-normal text-texto-terciario">
        <span className="block">{MENU_CUENTA.titulo}</span>
        <span className="block truncate text-cuerpo text-texto">{correo}</span>
      </DropdownMenuLabel>
      <DropdownMenuSeparator />
      <DropdownMenuItem asChild>
        <Link href="/ajustes">
          <Settings aria-hidden />
            {MENU_CUENTA.ajustes}
        </Link>
      </DropdownMenuItem>
      <DropdownMenuSeparator />
      <DropdownMenuItem onSelect={onSalir} variant="destructivo">
        <LogOut aria-hidden />
        {MENU_CUENTA.salir}
      </DropdownMenuItem>
    </>
  );
}

/** A dónde lleva el logo (design/pantallas/sp08 §6): con sesión al inicio, sin ella a la portada. */
export function hrefInicio(conSesion: boolean): string {
  return conSesion ? "/inicio" : "/";
}

export function Barra({
  migas = [],
  correo,
  onSalir,
  rutaSesion,
  cuota,
  cuotaMenu,
  acciones,
  administrador = false,
  className,
}: {
  migas?: Miga[];
  /** Correo de la sesión. Sin él, la barra es la pública (logo a «/», sin navegación). */
  correo?: string;
  onSalir?: () => void;
  rutaSesion?: string;
  cuota?: ReactNode;
  /** La cuota dentro del menú del teléfono (CuotaSesion variante «menu»). */
  cuotaMenu?: ReactNode;
  /** A la derecha, en la barra pública: «Iniciar sesión» y «Crear cuenta» (§7). */
  acciones?: ReactNode;
  /** SP9-A04: muestra «Administración» en la navegación (solo a una cuenta administradora). */
  administrador?: boolean;
  className?: string;
}) {
  return (
    <header
      className={cn(
        "flex min-h-12 flex-wrap items-center gap-3 bg-(--barra-fondo) px-4 py-2 text-cuerpo text-(--barra-texto) sm:gap-6 oscuro:border-b oscuro:border-borde print:hidden",
        className,
      )}
    >
      {/* El escudo marca el lugar del logotipo de Hannia (sistema.md §12.16). Desde SP8-A31 es
          un enlace al inicio: con sesión /inicio, sin sesión la portada. */}
      <Link
        href={hrefInicio(Boolean(correo))}
        aria-label="Sentinels, ir al inicio"
        className={cn(
          "inline-flex shrink-0 items-center gap-2 rounded-md font-semibold text-(--barra-texto) no-underline",
          focoBarra,
        )}
      >
        <ShieldCheck aria-hidden className="size-5 stroke-[1.75]" />
        Sentinels
      </Link>

      {rutaSesion ? <NavegacionSesion ruta={rutaSesion} administrador={administrador} /> : null}

      <nav aria-label="Migas" className="min-w-0 flex-1">
        <ol className="flex min-w-0 items-center gap-2 text-(--barra-texto-suave)">
          {migas.map((m, i) => {
            const ultima = i === migas.length - 1;
            return (
              <li key={`${m.texto}-${i}`} className="flex min-w-0 items-center gap-2">
                {i > 0 ? <span aria-hidden="true">/</span> : null}
                {ultima || !m.href ? (
                  <span aria-current={ultima ? "page" : undefined} className={cn("truncate", ultima && "text-(--barra-texto)")}>
                    {m.texto}
                  </span>
                ) : (
                  <Link
                    href={m.href}
                    className={cn("truncate rounded-xs text-(--barra-texto-suave) no-underline hover:text-(--barra-texto)", focoBarra)}
                  >
                    {m.texto}
                  </Link>
                )}
              </li>
            );
          })}
        </ol>
      </nav>

      {/* Bajo 640 px la cuota y el correo viven dentro del menú de 44 px (auditoría de P3). */}
      {cuota ? <div data-barra="cuota" className="hidden sm:block">{cuota}</div> : null}

      {acciones}

      {correo ? (
        <DropdownMenu>
          <DropdownMenuTrigger
            className={cn(
              "hidden h-7 shrink-0 items-center gap-1.5 rounded-md px-3 text-(--barra-texto-suave) hover:bg-(--barra-texto)/10 hover:text-(--barra-texto) sm:inline-flex [&_svg]:size-4 [&_svg]:stroke-[1.75]",
              focoBarra,
            )}
          >
            {correo}
            <ChevronDown aria-hidden />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-[200px]">
            <ContenidoMenuCuenta correo={correo} onSalir={onSalir} />
          </DropdownMenuContent>
        </DropdownMenu>
      ) : null}

      {rutaSesion ? (
        <MenuSesionTelefono
          ruta={rutaSesion}
          correo={correo}
          cuota={cuotaMenu}
          onSalir={onSalir}
          administrador={administrador}
        />
      ) : null}
    </header>
  );
}
