import { clsx, type ClassValue } from "clsx";
import { extendTailwindMerge } from "tailwind-merge";

// La rampa tipográfica y la sombra de design/sistema.md son nombres propios: sin
// registrarlos, tailwind-merge toma `text-cuerpo` por un color y lo borra al
// combinarlo con `text-texto`.
const twMerge = extendTailwindMerge({
  extend: {
    theme: {
      text: ["meta", "codigo", "cuerpo", "cuerpo-cuenta", "h3", "h2", "h1", "h1-cuenta", "cifra"],
      shadow: ["capa"],
      ease: ["marca", "salida"],
    },
  },
});

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
