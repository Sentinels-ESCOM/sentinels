"use client";

import { useState } from "react";
import { ChevronDown, ChevronRight, File, Folder } from "lucide-react";
import { cn } from "@/lib/utils";
import type { NodoArbol, ResumenArchivo } from "@/lib/editor";

// Árbol de archivos del editor (design/pantallas/sp08 §10): carpetas plegables, solo los .py se
// abren; críticas y altas por archivo del último análisis; el abierto marcado; punto `acento` si
// tiene cambios sin guardar.
export function ArbolArchivos({
  nodos,
  activo,
  conCambios,
  resumen,
  onAbrir,
}: {
  nodos: NodoArbol[];
  activo: string | null;
  conCambios: Set<string>;
  resumen: Map<string, ResumenArchivo>;
  onAbrir: (ruta: string) => void;
}) {
  return (
    <nav aria-label="Archivos del proyecto" className="rounded-xl border border-borde bg-superficie p-2">
      <div className="flex items-center px-2 pt-1 pb-2">
        <b className="text-meta font-medium text-texto-secundario">Archivos</b>
        <span className="ml-auto text-meta text-texto-terciario">crít. · altas</span>
      </div>
      {nodos.length === 0 ? (
        <p className="px-2 py-1 text-meta text-texto-terciario">El proyecto todavía no tiene archivos.</p>
      ) : (
        <ul>
          {nodos.map((n) => (
            <NodoItem key={n.ruta} nodo={n} nivel={0} {...{ activo, conCambios, resumen, onAbrir }} />
          ))}
        </ul>
      )}
    </nav>
  );
}

function NodoItem({
  nodo,
  nivel,
  activo,
  conCambios,
  resumen,
  onAbrir,
}: {
  nodo: NodoArbol;
  nivel: number;
  activo: string | null;
  conCambios: Set<string>;
  resumen: Map<string, ResumenArchivo>;
  onAbrir: (ruta: string) => void;
}) {
  const [abierta, setAbierta] = useState(true);
  const sangria = { paddingLeft: `${8 + nivel * 16}px` };
  const fila =
    "flex h-7 w-full items-center gap-2 rounded-md pr-2 text-left text-texto [&_svg]:size-4 [&_svg]:shrink-0 [&_svg]:stroke-[1.75] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco";

  if (nodo.tipo === "carpeta") {
    return (
      <li>
        <button type="button" aria-expanded={abierta} onClick={() => setAbierta(!abierta)} className={cn(fila, "hover:bg-superficie-suave")} style={sangria}>
          {abierta ? <ChevronDown aria-hidden className="text-texto-terciario" /> : <ChevronRight aria-hidden className="text-texto-terciario" />}
          <Folder aria-hidden className="text-texto-terciario" />
          <span className="truncate font-mono text-codigo">{nodo.nombre}</span>
        </button>
        {abierta ? (
          <ul>
            {nodo.hijos.map((h) => (
              <NodoItem key={h.ruta} nodo={h} nivel={nivel + 1} {...{ activo, conCambios, resumen, onAbrir }} />
            ))}
          </ul>
        ) : null}
      </li>
    );
  }

  const r = resumen.get(nodo.ruta);
  const conteos = r ? (
    <span className="ml-auto flex gap-1.5 text-meta font-semibold">
      {r.criticas > 0 ? <span className="text-critica">{r.criticas}</span> : null}
      {r.altas > 0 ? <span className="text-alta">{r.altas}</span> : null}
    </span>
  ) : null;

  if (!nodo.editable) {
    return (
      <li>
        <span className={cn(fila, "cursor-default text-texto-terciario")} style={sangria} title="Solo se pueden abrir archivos .py">
          <File aria-hidden />
          <span className="truncate font-mono text-codigo">{nodo.nombre}</span>
        </span>
      </li>
    );
  }

  const esActivo = activo === nodo.ruta;
  return (
    <li>
      <button
        type="button"
        aria-current={esActivo ? "true" : undefined}
        onClick={() => onAbrir(nodo.ruta)}
        className={cn(fila, esActivo ? "bg-fondo font-medium" : "hover:bg-superficie-suave")}
        style={sangria}
      >
        <File aria-hidden className="text-texto-terciario" />
        <span className="truncate font-mono text-codigo">{nodo.nombre}</span>
        {conCambios.has(nodo.ruta) ? (
          <span aria-label="cambios sin guardar" className="size-2 shrink-0 rounded-full bg-acento" />
        ) : null}
        {conteos}
      </button>
    </li>
  );
}
