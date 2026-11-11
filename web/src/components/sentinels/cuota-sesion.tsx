"use client";

import { useEffect, useState } from "react";
import {
  consultarCuotaIa,
  EVENTO_CUOTA_IA,
  textoCuotaIa,
  textoGastoConsulta,
  type EstadoCuota,
} from "@/lib/cuota-ia";

/**
 * En la barra («barra», texto claro sobre petróleo) o dentro del menú del teléfono («menu», sobre
 * superficie clara; S033-P5): mismo dato, colores de cada fondo.
 */
export function CuotaSesion({ variante = "barra" }: { variante?: "barra" | "menu" }) {
  const suave = variante === "menu" ? "text-texto-terciario" : "text-(--barra-texto-suave)";
  const fuerte = variante === "menu" ? "text-texto" : "text-(--barra-texto)";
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
      <span role="status" aria-live="polite" className={`text-meta ${suave}`}>
        Consultas de IA hoy: cargando…
      </span>
    );
  }

  if (estado.tipo === "error") {
    return (
      <span role="alert" className={`text-meta ${fuerte}`}>
        {estado.mensaje}
      </span>
    );
  }

  return (
    <span role="status" aria-live="polite" className={`text-meta ${fuerte}`}>
      {textoCuotaIa(estado.cuota)}
      <span className={suave}> · {textoGastoConsulta()}</span>
    </span>
  );
}
