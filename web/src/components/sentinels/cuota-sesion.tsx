"use client";

import { useEffect, useState } from "react";
import { consultarCuotaIa, type EstadoCuota } from "@/lib/cuota-ia";

export function CuotaSesion() {
  const [estado, setEstado] = useState<EstadoCuota | { tipo: "cargando" }>({
    tipo: "cargando",
  });

  useEffect(() => {
    let activo = true;
    void consultarCuotaIa().then((resultado) => {
      if (activo) setEstado(resultado);
    });
    return () => {
      activo = false;
    };
  }, []);

  if (estado.tipo === "cargando") {
    return (
      <span role="status" aria-live="polite" className="text-meta text-(--barra-texto-suave)">
        Consultas de IA hoy: cargando…
      </span>
    );
  }

  if (estado.tipo === "error") {
    return (
      <span role="alert" className="text-meta text-(--barra-texto)">
        {estado.mensaje}
      </span>
    );
  }

  return (
    <span role="status" aria-live="polite" className="text-meta text-(--barra-texto)">
      Consultas de IA hoy: quedan {estado.cuota.restantes} de {estado.cuota.limite}
    </span>
  );
}
