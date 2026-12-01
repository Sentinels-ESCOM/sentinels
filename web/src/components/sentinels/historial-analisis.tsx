"use client";

// Historial de análisis del proyecto (RF-27, SP9-A03.3): la lista (más nuevo primero) y la
// comparación de dos análisis por la clave del hallazgo. Con un solo análisis pide analizar otra vez.

import { useCallback, useEffect, useState } from "react";
import { apiJson, ErrorApi } from "@/lib/api";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

interface AnalisisHistorial {
  id: string;
  total: number;
  creado_en: string;
  version_motor?: string;
  version_codigo?: string;
}

interface Comparacion {
  nuevos: unknown[];
  resueltos: unknown[];
  persistentes: unknown[];
}

const formatearFecha = (iso: string) => {
  const fecha = new Date(iso);
  return Number.isNaN(fecha.getTime())
    ? "fecha desconocida"
    : fecha.toLocaleString("es-MX", { dateStyle: "medium", timeStyle: "short" });
};

export function PresentacionHistorial({
  lista,
  comparacion,
  onA,
  onB,
  onComparar,
}: {
  lista: AnalisisHistorial[];
  comparacion: Comparacion | null;
  onA?: (id: string) => void;
  onB?: (id: string) => void;
  onComparar?: () => void;
}) {
  if (lista.length === 0) return <p>Este proyecto todavía no tiene análisis.</p>;
  if (lista.length === 1) return <p>Hay un solo análisis. Analiza otra vez para comparar.</p>;
  return (
    <section aria-label="Historial de análisis">
      <ul>
        {lista.map((an) => (
          <li key={an.id}>
            {formatearFecha(an.creado_en)} · <Badge>{an.total} hallazgos</Badge>
            <Button variant="secundario" size="sm" onClick={() => onA?.(an.id)}>Usar como a</Button>
            <Button variant="secundario" size="sm" onClick={() => onB?.(an.id)}>Usar como b</Button>
          </li>
        ))}
      </ul>
      <Button onClick={() => onComparar?.()}>Comparar</Button>
      {comparacion && (
        <div>
          <p>Nuevos: {comparacion.nuevos.length}</p>
          <p>Resueltos: {comparacion.resueltos.length}</p>
          <p>Persistentes: {comparacion.persistentes.length}</p>
        </div>
      )}
    </section>
  );
}

export function HistorialAnalisis({ proyectoId }: { proyectoId: string }) {
  const [lista, setLista] = useState<AnalisisHistorial[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [a, setA] = useState<string | null>(null);
  const [b, setB] = useState<string | null>(null);
  const [comparacion, setComparacion] = useState<Comparacion | null>(null);

  const cargar = useCallback(async () => {
    setError(null);
    try {
      const datos = await apiJson(`/proyectos/${proyectoId}/analisis`);
      if (!Array.isArray(datos)) throw new Error("Respuesta inesperada del historial.");
      setLista(datos as AnalisisHistorial[]);
    } catch (e) {
      setLista(null);
      setError(e instanceof ErrorApi ? e.message : "No se pudo cargar el historial.");
    }
  }, [proyectoId]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  const comparar = async () => {
    if (!a || !b) return;
    setError(null);
    try {
      setComparacion(
        (await apiJson(`/proyectos/${proyectoId}/analisis/comparar?a=${a}&b=${b}`)) as Comparacion
      );
    } catch (e) {
      setComparacion(null);
      setError(e instanceof ErrorApi ? e.message : "No se pudo comparar los análisis.");
    }
  };

  if (error) {
    return (
      <Alert>
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }
  if (lista === null) return <p>Cargando historial…</p>;
  if (lista.length === 0) return <p>Este proyecto todavía no tiene análisis.</p>;
  if (lista.length === 1) {
    return <p>Hay un solo análisis. Analiza otra vez para comparar.</p>;
  }

  return (
    <section aria-label="Historial de análisis">
      <ul>
        {lista.map((an) => (
          <li key={an.id}>
            {formatearFecha(an.creado_en)} · <Badge>{an.total} hallazgos</Badge>
            <Button variant="secundario" size="sm" onClick={() => setA(an.id)}>Usar como a</Button>
            <Button variant="secundario" size="sm" onClick={() => setB(an.id)}>Usar como b</Button>
          </li>
        ))}
      </ul>
      <Button onClick={comparar} disabled={!a || !b}>Comparar</Button>
      {comparacion && (
        <div>
          <p>Nuevos: {comparacion.nuevos.length}</p>
          <p>Resueltos: {comparacion.resueltos.length}</p>
          <p>Persistentes: {comparacion.persistentes.length}</p>
        </div>
      )}
    </section>
  );
}
