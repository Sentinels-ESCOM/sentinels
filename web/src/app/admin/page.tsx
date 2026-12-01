"use client";

// Administración (SP9-A04.3, RF-28): cuota de consultas de IA, reglas activas y modelo.
// Quien no es administrador ve «Sin permiso» (la API responde 403 y la base no le da filas).

import { useCallback, useEffect, useState } from "react";
import { PaginaApp } from "@/components/sentinels/pagina-app";
import { PanelAdministracion, type ResultadoGuardado } from "@/components/sentinels/panel-administracion";
import {
  guardarConfiguracion,
  leerConfiguracion,
  type EntradaConfiguracion,
  type EstadoAdministracion,
} from "@/lib/administracion";

export default function AdministracionPage() {
  const [estado, setEstado] = useState<EstadoAdministracion>({ tipo: "cargando" });

  const cargar = useCallback(() => {
    setEstado({ tipo: "cargando" });
    // S042-P3 (l): si la API tarda más de 5 s, se avisa que el servidor está despertando
    void leerConfiguracion({
      alTardar: () =>
        setEstado((actual) =>
          actual.tipo === "cargando" ? { tipo: "cargando", despertando: true } : actual,
        ),
    }).then(setEstado);
  }, []);

  useEffect(() => {
    cargar();
  }, [cargar]);

  async function guardar(entrada: EntradaConfiguracion): Promise<ResultadoGuardado> {
    const resultado = await guardarConfiguracion(entrada);
    if (resultado.tipo === "lista") {
      setEstado(resultado);
      return { ok: true };
    }
    if (resultado.tipo === "sin-permiso") {
      setEstado(resultado);
    }
    return { ok: false, mensaje: "mensaje" in resultado ? resultado.mensaje : "No se pudo guardar." };
  }

  return (
    <div className="min-h-screen bg-fondo font-sans text-texto">
      <PaginaApp ancho="lista">
        <div className="border-b border-borde pb-4">
          <h1 className="text-h1 font-bold text-marca">Administración</h1>
          <p className="text-meta text-texto-suave">
            Cuota de consultas de IA, reglas activas y modelo. Aplica a todas las cuentas.
          </p>
        </div>
        <PanelAdministracion estado={estado} onReintentar={cargar} onGuardar={guardar} />
      </PaginaApp>
    </div>
  );
}
