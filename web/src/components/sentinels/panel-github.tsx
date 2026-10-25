"use client";

// Pestaña GitHub de la carga (SP5-A11.1 y A11.2): «Conectar GitHub», la lista de repositorios
// que el usuario autorizó en la GitHub App (ADR-0010) y «Cargar» sobre el elegido. Con
// cualquier fallo se borra la lista y se dice por qué; nunca se muestran repositorios viejos.

import { useCallback, useEffect, useState } from "react";
import { GitBranch, Lock, Globe } from "lucide-react";
import { apiJson, ErrorApi } from "@/lib/api";
import {
  CLAVE_PROYECTO_RETORNO,
  desconectarGithub,
  estadoDesdeError,
  leerRepos,
  pedirInstalacion,
  type EstadoGithub,
} from "@/lib/github";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Empty } from "@/components/sentinels/empty";

interface ArchivoInfo {
  ruta: string;
  lineas: number;
  analizable: boolean;
}

const formatearFecha = (iso: string) => {
  const fecha = new Date(iso);
  return Number.isNaN(fecha.getTime())
    ? "fecha desconocida"
    : fecha.toLocaleDateString("es-MX", { year: "numeric", month: "short", day: "numeric" });
};

export function PanelGithub({
  proyectoId,
  onCargado,
}: {
  proyectoId: string;
  onCargado: (archivos: ArchivoInfo[], repo: string) => void;
}) {
  const [estado, setEstado] = useState<EstadoGithub>({ tipo: "cargando" });
  const [cargandoRepo, setCargandoRepo] = useState<string | null>(null);
  const [conectando, setConectando] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);

  const consultar = useCallback(async () => {
    setEstado({ tipo: "cargando" });
    setEstado(await leerRepos());
  }, []);

  useEffect(() => {
    consultar();
  }, [consultar]);

  // Lleva a GitHub para instalar la app o cambiar qué repositorios ve Sentinels
  const irAGithub = async () => {
    setConectando(true);
    setAviso(null);
    try {
      const url = await pedirInstalacion();
      try {
        sessionStorage.setItem(CLAVE_PROYECTO_RETORNO, `/proyectos/${proyectoId}`);
      } catch {
        // Sin sessionStorage se regresa a la lista de proyectos
      }
      window.location.assign(url);
    } catch (error) {
      const siguiente = estadoDesdeError(error);
      setAviso(siguiente.tipo === "conectado" || siguiente.tipo === "cargando" ? null : siguiente.mensaje);
      setConectando(false);
    }
  };

  const desconectar = async () => {
    setAviso(null);
    try {
      await desconectarGithub();
      await consultar();
    } catch (error) {
      setAviso(error instanceof Error ? error.message : "No se pudo desconectar GitHub.");
    }
  };

  const cargar = async (repo: string) => {
    setCargandoRepo(repo);
    setAviso(null);
    try {
      const data = (await apiJson(`/proyectos/${proyectoId}/github`, {
        method: "POST",
        body: JSON.stringify({ repo }),
      })) as { archivos?: ArchivoInfo[] };
      onCargado(data?.archivos ?? [], repo);
    } catch (error) {
      if (error instanceof ErrorApi && error.status === 401) {
        // Permiso retirado o app desinstalada mientras la lista estaba abierta
        setEstado(estadoDesdeError(error));
      } else if (error instanceof ErrorApi && error.status === 404) {
        setAviso(`«${repo}» ya no está autorizado o no existe. Se actualizó la lista.`);
        await consultar();
      } else {
        setAviso(error instanceof Error ? error.message : "No se pudo cargar el repositorio.");
      }
    } finally {
      setCargandoRepo(null);
    }
  };

  return (
    <section aria-labelledby="titulo-github-cuenta" className="space-y-3">
      <h3 id="titulo-github-cuenta" className="text-cuerpo font-semibold text-texto">
        Repositorios de tu cuenta de GitHub
      </h3>

      {aviso ? (
        <Alert estado="error">
          <AlertDescription>{aviso}</AlertDescription>
        </Alert>
      ) : null}

      {estado.tipo === "cargando" ? (
        <p className="text-meta text-texto-suave" aria-live="polite">
          Consultando GitHub…
        </p>
      ) : null}

      {estado.tipo === "sin-conexion" ? (
        <div className="rounded-md border border-borde">
          <Empty
            icono={GitBranch}
            titulo="GitHub no está conectado"
            accion={
              <Button variant="primario" onClick={irAGithub} disabled={conectando} aria-busy={conectando}>
                {conectando ? "Abriendo GitHub…" : "Conectar GitHub"}
              </Button>
            }
          >
            {estado.mensaje} En GitHub eliges uno por uno qué repositorios puede leer Sentinels, y puedes
            quitarlos cuando quieras.
          </Empty>
        </div>
      ) : null}

      {estado.tipo === "no-disponible" ? (
        <Alert estado="info">
          <AlertDescription>{estado.mensaje}</AlertDescription>
        </Alert>
      ) : null}

      {estado.tipo === "error" ? (
        <Alert estado="error">
          <AlertDescription className="flex w-full items-center justify-between gap-4">
            <span>No se pudo consultar GitHub: {estado.mensaje}</span>
            <Button variant="secundario" size="sm" onClick={consultar}>
              Reintentar
            </Button>
          </AlertDescription>
        </Alert>
      ) : null}

      {estado.tipo === "conectado" ? (
        <div className="space-y-3">
          {estado.repos.length === 0 ? (
            <p className="text-cuerpo text-texto-suave">
              Todavía no autorizaste ningún repositorio. Elige cuáles en GitHub.
            </p>
          ) : (
            <ul className="divide-y divide-borde rounded-md border border-borde">
              {estado.repos.map((repo) => (
                <li
                  key={repo.nombre}
                  className="flex flex-col gap-2 px-4 py-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="space-y-1">
                    <p className="font-mono text-cuerpo text-texto">{repo.nombre}</p>
                    <p className="flex items-center gap-2 text-meta text-texto-suave">
                      <Badge variant={repo.privado ? "marca" : "neutro"}>
                        {repo.privado ? <Lock aria-hidden /> : <Globe aria-hidden />}
                        {repo.privado ? "Privado" : "Público"}
                      </Badge>
                      Actualizado: {formatearFecha(repo.actualizado)}
                    </p>
                  </div>
                  <Button
                    variant="primario"
                    size="sm"
                    onClick={() => cargar(repo.nombre)}
                    disabled={cargandoRepo !== null}
                    aria-busy={cargandoRepo === repo.nombre}
                    aria-label={`Cargar ${repo.nombre}`}
                  >
                    {cargandoRepo === repo.nombre ? "Cargando…" : "Cargar"}
                  </Button>
                </li>
              ))}
            </ul>
          )}
          <div className="flex flex-wrap gap-2">
            <Button variant="secundario" size="sm" onClick={irAGithub} disabled={conectando}>
              {conectando ? "Abriendo GitHub…" : "Elegir repositorios en GitHub"}
            </Button>
            <Button variant="fantasma" size="sm" onClick={desconectar}>
              Desconectar GitHub
            </Button>
          </div>
        </div>
      ) : null}
    </section>
  );
}
