"use client";

import Link from "next/link";
import { Menu } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

const focoBarra =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-(--barra-foco)";

// Navegación principal (design/pantallas/sp08 §6): «Inicio · Proyectos · Ajustes» con
// aria-current en la activa. En el teléfono pasa a un menú de 44 px.
export const ENLACES_SESION = [
  { href: "/inicio", texto: "Inicio" },
  { href: "/proyectos", texto: "Proyectos" },
  { href: "/ajustes", texto: "Ajustes" },
] as const;

export function esRutaActual(ruta: string, href: string): boolean {
  return ruta === href || ruta.startsWith(`${href}/`);
}

export function NavegacionSesion({ ruta }: { ruta: string }) {
  return (
    <>
      <nav aria-label="Navegación principal" className="hidden sm:block">
        <ul className="flex items-center gap-1 text-cuerpo">
          {ENLACES_SESION.map(({ href, texto }) => {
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

      <DropdownMenu>
        <DropdownMenuTrigger
          aria-label="Menú"
          className={cn(
            "ml-auto inline-flex size-11 items-center justify-center rounded-md text-(--barra-texto) sm:hidden",
            "hover:bg-(--barra-texto)/10 [&_svg]:size-5 [&_svg]:stroke-[1.75]",
            focoBarra,
          )}
        >
          <Menu aria-hidden />
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end" className="min-w-48">
          {ENLACES_SESION.map(({ href, texto }) => (
            <DropdownMenuItem key={href} asChild className="min-h-11">
              <Link href={href} aria-current={esRutaActual(ruta, href) ? "page" : undefined}>
                {texto}
              </Link>
            </DropdownMenuItem>
          ))}
        </DropdownMenuContent>
      </DropdownMenu>
    </>
  );
}
