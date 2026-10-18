"use client"

import {
  CircleCheckIcon,
  InfoIcon,
  Loader2Icon,
  TriangleAlertIcon,
} from "lucide-react"
import { useTheme } from "next-themes"
import { Toaster as Sonner, type ToasterProps } from "sonner"

// Toast (design/componentes.md § Skeleton · Empty · Toast): superficie elevada,
// borde y shadow-capa; abajo a la derecha, 4 s. Los errores no van en toast: van en
// un Alert junto a lo que falló, por eso no hay ícono de error aquí.
const Toaster = ({ ...props }: ToasterProps) => {
  // next-themes devuelve las claves internas ("light" | "dark" | "system"), que son
  // justo las que entiende Sonner.
  const { theme = "system" } = useTheme()

  return (
    <Sonner
      theme={theme as ToasterProps["theme"]}
      position="bottom-right"
      duration={4000}
      className="toaster group"
      icons={{
        success: <CircleCheckIcon className="size-4 stroke-[1.75] text-exito" aria-hidden />,
        info: <InfoIcon className="size-4 stroke-[1.75] text-info" aria-hidden />,
        warning: <TriangleAlertIcon className="size-4 stroke-[1.75] text-aviso" aria-hidden />,
        loading: <Loader2Icon className="size-4 stroke-[1.75] text-info motion-safe:animate-spin" aria-hidden />,
      }}
      toastOptions={{
        classNames: {
          toast: "font-sans text-cuerpo shadow-capa",
        },
      }}
      style={
        {
          "--normal-bg": "var(--color-superficie-elevada)",
          "--normal-text": "var(--color-texto)",
          "--normal-border": "var(--color-borde)",
          "--border-radius": "var(--radius-md)",
        } as React.CSSProperties
      }
      {...props}
    />
  )
}

export { Toaster }
