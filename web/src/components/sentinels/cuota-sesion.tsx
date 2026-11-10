"use client";

import { useEffect, useState } from "react";
import {
  consultarCuotaIa,
  EVENTO_CUOTA_IA,
  textoCuotaIa,
  textoGastoConsulta,
  type EstadoCuota,
} from "@/lib/cuota-ia";

export function CuotaSesion() {
  const [estado, setEstado] = useState<EstadoCuota | { tipo: "cargando" }>({
    tipo: "cargando",
  });

  useEffect(() => {
    let activo = true;
    const leer = () => {
      void consultarCuotaIa().then((resultado) => {
        if (activo) setEstado(resultado);
      });
    };
    leer();
    // Después de cada consulta de IA el número baja sin recargar la página (SP7-A22.2)
    window.addEventListener(EVENTO_CUOTA_IA, leer);
    return () => {
      activo = false;
      window.removeEventListener(EVENTO_CUOTA_IA, leer);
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
      {textoCuotaIa(estado.cuota)}
      <span className="text-(--barra-texto-suave)"> · {textoGastoConsulta()}</span>
    </span>
  );
}
