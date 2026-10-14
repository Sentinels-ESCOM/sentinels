import type { ReactNode } from "react";
import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

// Empty (design/componentes.md § Skeleton · Empty · Toast): ícono 20 en círculo de
// 40, título 17/600, texto en texto-suave sobre superficie y una sola acción.
export function Empty({
  icono: Icono,
  titulo,
  children,
  accion,
  className,
}: {
  icono: LucideIcon;
  titulo: string;
  children?: ReactNode;
  accion?: ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("flex flex-col items-center gap-2 px-6 py-10 text-center", className)}>
      <span className="mb-1 flex size-10 items-center justify-center rounded-full bg-superficie-suave text-texto-terciario">
        <Icono aria-hidden className="size-5 stroke-[1.75]" />
      </span>
      <p className="text-h3 font-semibold text-texto">{titulo}</p>
      {children ? <p className="max-w-[48ch] text-cuerpo text-texto-suave">{children}</p> : null}
      {accion ? <div className="mt-2">{accion}</div> : null}
    </div>
  );
}
