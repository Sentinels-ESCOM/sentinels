import { dosAlternativas } from "@/lib/__fixtures__/alternativas";
import type { RespuestaAlternativas } from "@/lib/alternativas";
import type { TiemposAlternativa } from "@/lib/tiempos";

// SP8-A15: respuestas simuladas con `tiempos` del contrato v0.8 (los números son los del diseño,
// design/pantallas/sp08/imagenes/tiempos.png). Mejora: 12.4 → 3.1 ms, 75 %, 15 corridas.
// Más lenta: 12.4 → 14.6 ms, −17.7 % (se muestra «18 % más lenta»).

export const tiemposMejora: TiemposAlternativa = {
  estado: "medido",
  original_ms: 12.4,
  optimizada_ms: 3.1,
  mejora_pct: 75,
  corridas: 15,
  motivo: null,
};

export const tiemposMasLenta: TiemposAlternativa = {
  estado: "medido",
  original_ms: 12.4,
  optimizada_ms: 14.6,
  mejora_pct: -17.7,
  corridas: 15,
  motivo: null,
};

export const tiemposSinEntrada: TiemposAlternativa = {
  estado: "no medido",
  motivo: "No hay una entrada fija para medir esta función.",
};

export const tiemposSinEntorno: TiemposAlternativa = {
  estado: "no medido",
  motivo: "El entorno aislado no está disponible.",
};

/** Comparación del diseño: alternativa 1 con 75 % menos, alternativa 2 «No medido». */
export const optimizacionConTiempos: RespuestaAlternativas = {
  ...dosAlternativas,
  alternativas: [
    { ...dosAlternativas.alternativas[0], tiempos: tiemposMejora },
    { ...dosAlternativas.alternativas[1], tiempos: tiemposSinEntorno },
  ],
};
