"use client";

import { useTheme } from "next-themes";
import { Monitor, Moon, Sun, SunMoon } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuLabel,
  DropdownMenuRadioGroup,
  DropdownMenuRadioItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

// Selector «Claro · Oscuro · Sistema» (design/componentes.md § Barra superior y
// selector de modo). Va dentro del menú del usuario; como ese menú solo se abre en el
// cliente, no necesita la guarda `mounted` contra el desajuste de hidratación.
export function SelectorTema() {
  const { theme, setTheme } = useTheme();
  return (
    <>
      <DropdownMenuLabel className="text-meta text-texto-terciario">Tema</DropdownMenuLabel>
      <DropdownMenuRadioGroup value={theme ?? "system"} onValueChange={setTheme}>
        <DropdownMenuRadioItem value="light">
          <Sun aria-hidden />
          Claro
        </DropdownMenuRadioItem>
        <DropdownMenuRadioItem value="dark">
          <Moon aria-hidden />
          Oscuro
        </DropdownMenuRadioItem>
        <DropdownMenuRadioItem value="system">
          <Monitor aria-hidden />
          Sistema
        </DropdownMenuRadioItem>
      </DropdownMenuRadioGroup>
    </>
  );
}

// El mismo selector con su propio disparador, para pantallas sin barra (p. ej. /diseno).
// El texto del botón no depende del tema elegido, así el HTML del servidor y el del
// cliente coinciden.
export function MenuTema() {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="secundario" size="sm">
          <SunMoon aria-hidden />
          Tema
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-[200px]">
        <SelectorTema />
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
