import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

// Sello de procedencia, la firma del sistema (design/sistema.md §1): una marca de
// 2×12 px sólida en `marca` si lo detectó una regla; discontinua en `aviso` si lo
// produjo un modelo sin validar.
export function Procedencia({
  origen,
  children,
  className,
}: {
  origen: "regla" | "ia";
  children: ReactNode;
  className?: string;
}) {
  return (
    <span
      data-origen={origen}
      className={cn("inline-flex min-w-0 items-center gap-2 font-mono text-codigo text-texto-terciario", className)}
    >
      <span
        aria-hidden="true"
        className={cn("h-3 shrink-0", origen === "regla" ? "w-0.5 bg-marca" : "w-0 border-l-2 border-dashed border-aviso")}
      />
      <span className="truncate">{children}</span>
    </span>
  );
}
