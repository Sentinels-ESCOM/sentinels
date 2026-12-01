"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { LogOut, Menu } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const focoBarra =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--barra-foco)";

// Navegación principal (design/pantallas/sp08 §6): «Inicio · Proyectos · Ajustes» con
// aria-current en la activa. En el teléfono (bajo 640 px) todo pasa a un menú de 44 px:
// navegación, cuota y cuenta (MenuSesionTelefono; ajuste de la auditoría de P3).
export const ENLACES_SESION = [
  { href: "/inicio", texto: "Inicio" },
  { href: "/proyectos", texto: "Proyectos" },
  { href: "/ajustes", texto: "Ajustes" },
] as const;

// SP9-A04 (RF-28): «Administración» solo para una cuenta administradora (lo decide la API/base).
export const ENLACE_ADMINISTRACION = { href: "/admin", texto: "Administración" } as const;

export function enlacesSesion(administrador = false) {
  return administrador ? [...ENLACES_SESION, ENLACE_ADMINISTRACION] : [...ENLACES_SESION];
}

export function esRutaActual(ruta: string, href: string): boolean {
  return ruta === href || ruta.startsWith(`${href}/`);
}

export function NavegacionSesion({
  ruta,
  administrador = false,
}: {
  ruta: string;
  administrador?: boolean;
}) {
  return (
    <nav aria-label="Navegación principal" className="hidden sm:block">
      <ul className="flex items-center gap-1 text-cuerpo">
        {enlacesSesion(administrador).map(({ href, texto }) => {
          const actual = esRutaActual(ruta, href);
          return (
            <li key={href}>
              <Link
                href={href}
                aria-current={actual ? "page" : undefined}
                className={cn(
                  "inline-flex rounded-md px-2.5 py-1.5 text-(--barra-texto-suave) no-underline hover:text-(--barra-texto)",
                  actual && "bg-(--barra-texto)/10 font-medium text-(--barra-texto)",
                  focoBarra,
                )}
              >
                {texto}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

/** El menú de 44 px del teléfono: la barra queda logo + menú (imagenes/inicio-telefono.png). */
export function MenuSesionTelefono({
  ruta,
  correo,
  cuota,
  onSalir,
  administrador = false,
}: {
  ruta: string;
  correo?: string;
  cuota?: ReactNode;
  onSalir?: () => void;
  administrador?: boolean;
}) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger
        aria-label="Menú"
        className={cn(
          "ml-auto inline-flex size-11 shrink-0 items-center justify-center rounded-md text-(--barra-texto) sm:hidden",
          "hover:bg-(--barra-texto)/10 [&_svg]:size-5 [&_svg]:stroke-[1.75]",
          focoBarra,
        )}
      >
        <Menu aria-hidden />
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="min-w-60">
        {correo ? (
          <DropdownMenuLabel className="text-meta font-normal text-texto-terciario">
            <span className="block">Sesión iniciada como</span>
            <span className="block truncate text-cuerpo text-texto">{correo}</span>
          </DropdownMenuLabel>
        ) : null}
        {cuota ? <div className="px-2 pb-2">{cuota}</div> : null}
        {correo || cuota ? <DropdownMenuSeparator /> : null}
        {enlacesSesion(administrador).map(({ href, texto }) => (
          <DropdownMenuItem key={href} asChild className="min-h-11">
            <Link href={href} aria-current={esRutaActual(ruta, href) ? "page" : undefined}>
              {texto}
            </Link>
          </DropdownMenuItem>
        ))}
        {onSalir ? (
          <>
            <DropdownMenuSeparator />
            <DropdownMenuItem onSelect={onSalir} variant="destructivo" className="min-h-11">
              <LogOut aria-hidden />
              Salir
            </DropdownMenuItem>
          </>
        ) : null}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
