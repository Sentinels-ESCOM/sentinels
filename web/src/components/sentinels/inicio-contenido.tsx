import type { ReactNode } from "react";
import Link from "next/link";
import { BookOpen, Check, FolderPlus, History, ListChecks, Plus, TriangleAlert, Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Empty } from "@/components/sentinels/empty";
import { Estado } from "@/components/sentinels/estado";
import { Muescas, SEVERIDADES, type Severidad } from "@/components/sentinels/badge-severidad";
import { cn } from "@/lib/utils";
import type { EstadoCuota } from "@/lib/cuota-ia";
import type { EstadoServicio } from "@/lib/estado-servicio";
import {
  conteosWeb,
  fechaRelativa,
  textoSubtitulo,
  type DatosInicio,
  type ProyectoInicio,
} from "@/lib/inicio";

// Inicio con sesión (design/pantallas/sp08/README.md §6, imagenes/inicio.png e
// inicio-telefono.png). Solo pinta lo que recibe: los datos los trae app/inicio/page.tsx.
// Textos, orden y componentes del diseño; colores solo por tokens.

const ORDEN: Severidad[] = ["critica", "alta", "media", "baja"];

const tarjeta = "rounded-xl border border-borde bg-superficie";
const enlace = "font-medium text-marca underline hover:text-marca-hover";

/** Un enlace que todavía no lleva a ningún lado (no se inventa la página, §6). */
function Proximamente({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <span aria-disabled="true" title="Próximamente" className={cn("cursor-not-allowed text-texto-terciario", className)}>
      {children}
    </span>
  );
}

function TiraInicio({ datos }: { datos: DatosInicio }) {
  const conteos = conteosWeb(datos.hallazgos);
  return (
    <section
      aria-label="Hallazgos abiertos"
      className={cn(tarjeta, "flex min-h-10 flex-wrap items-center gap-x-4 gap-y-2 px-4 py-1.5 tabular-nums")}
    >
      <span className="mr-1 hidden text-meta text-texto-terciario sm:inline">Hallazgos en tus proyectos</span>
      {ORDEN.map((nivel) => (
        <Link
          key={nivel}
          href="/proyectos"
          className="inline-flex items-center gap-2 rounded-md px-2 py-1 text-texto no-underline hover:bg-superficie-suave focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foco"
        >
          <Muescas nivel={nivel} className={SEVERIDADES[nivel].color} />
          <span className={cn("font-semibold", SEVERIDADES[nivel].color)}>{conteos[nivel]}</span>
          {SEVERIDADES[nivel].texto}
        </Link>
      ))}
      <span className="ml-auto hidden text-meta text-texto-terciario sm:inline">del último análisis de cada proyecto</span>
    </section>
  );
}

function LoMasGrave({ proyecto }: { proyecto: ProyectoInicio }) {
  const ultimo = proyecto.ultimo_analisis;
  if (!ultimo) return <span className="text-texto-terciario">—</span>;
  const criticas = ultimo.por_severidad["crítica"];
  const altas = ultimo.por_severidad.alta;
  if (criticas === 0 && altas === 0) return <span className="text-texto-terciario">Sin críticos ni altos</span>;
  return (
    <span>
      <span className="font-semibold text-critica">{criticas}</span> crít. ·{" "}
      <span className="font-semibold text-alta">{altas}</span> {altas === 1 ? "alta" : "altas"}
    </span>
  );
}

function AccionesProyecto({ proyecto }: { proyecto: ProyectoInicio }) {
  const id = encodeURIComponent(proyecto.id);
  return (
    <span className="whitespace-nowrap">
      {proyecto.ultimo_analisis ? (
        <Link href={`/proyectos/${id}/analisis`} className={enlace}>
          Ver hallazgos
        </Link>
      ) : (
        <Link href={`/proyectos/${id}`} className={enlace}>
          Analizar
        </Link>
      )}{" "}
      ·{" "}
      <Link href={`/proyectos/${id}/codigo`} className="text-marca underline hover:text-marca-hover">
        Código
      </Link>
    </span>
  );
}

function ProyectosRecientes({ datos, ahora }: { datos: DatosInicio; ahora: Date }) {
  return (
    <section aria-labelledby="titulo-recientes" className={cn(tarjeta, "min-w-0 flex-[999_1_560px] overflow-hidden")}>
      <div className="flex h-12 items-center border-b border-borde px-4">
        <h2 id="titulo-recientes" className="text-h3 font-semibold text-texto">
          Proyectos recientes
        </h2>
        <Link href="/proyectos" className={cn(enlace, "ml-auto")}>
          Ver todos
        </Link>
      </div>

      {/* Escritorio: tabla. */}
      <div className="hidden overflow-x-auto md:block">
        <table className="w-full border-collapse text-cuerpo">
          <thead>
            <tr className="h-8 bg-superficie-suave text-left text-meta text-texto-secundario">
              <th scope="col" className="px-3 font-medium">Proyecto</th>
              <th scope="col" className="px-3 font-medium">Último análisis</th>
              <th scope="col" className="px-3 font-medium">Estado</th>
              <th scope="col" className="px-3 font-medium">Lo más grave</th>
              <th scope="col" className="px-3">
                <span className="sr-only">Acciones</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {datos.proyectos.map((p) => (
              <tr key={p.id} className="h-10 border-t border-borde">
                <td className="px-3 py-1">
                  <Link href={`/proyectos/${encodeURIComponent(p.id)}`} className="font-medium text-texto no-underline hover:underline">
                    {p.nombre}
                  </Link>
                  {p.origen ? <div className="font-mono text-meta text-texto-terciario">{p.origen}</div> : null}
                </td>
                <td className="px-3 text-texto-secundario">
                  {p.ultimo_analisis ? fechaRelativa(p.ultimo_analisis.creado_en, ahora) : "sin analizar"}
                </td>
                <td className="px-3">
                  <Estado estado={p.ultimo_analisis ? "analizado" : "sin-analizar"} />
                </td>
                <td className="px-3">
                  <LoMasGrave proyecto={p} />
                </td>
                <td className="px-3 text-right">
                  <AccionesProyecto proyecto={p} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Teléfono: lista de una columna (imagenes/inicio-telefono.png). */}
      <ul className="md:hidden">
        {datos.proyectos.map((p) => (
          <li key={p.id} className="border-t border-borde">
            <Link
              href={`/proyectos/${encodeURIComponent(p.id)}`}
              className="flex min-h-14 items-center gap-2 px-4 py-2 text-texto no-underline"
            >
              <span className="min-w-0 flex-1">
                <span className="block font-medium">{p.nombre}</span>
                <span className="block text-meta text-texto-terciario">
                  {p.ultimo_analisis ? fechaRelativa(p.ultimo_analisis.creado_en, ahora) : "sin analizar"}
                </span>
              </span>
              {p.ultimo_analisis ? (
                <>
                  <span className="font-semibold text-critica">{p.ultimo_analisis.por_severidad["crítica"]}</span>
                  <span className="font-semibold text-alta">{p.ultimo_analisis.por_severidad.alta}</span>
                </>
              ) : (
                <span className="text-meta text-texto-terciario">Sin analizar</span>
              )}
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

function CuotaInicio({ cuota }: { cuota: EstadoCuota | null }) {
  return (
    <section aria-labelledby="titulo-cuota" className={cn(tarjeta, "p-4")}>
      <h2 id="titulo-cuota" className="mb-2 text-cuerpo font-semibold text-texto">
        Consultas de IA hoy
      </h2>
      {cuota === null ? (
        <p role="status" className="text-texto-terciario">
          Cargando…
        </p>
      ) : cuota.tipo === "error" ? (
        <p role="alert" className="text-texto-secundario">
          {cuota.mensaje}
        </p>
      ) : (
        <>
          <div className="flex items-baseline gap-1.5">
            <span className="text-cifra font-semibold text-marca">{cuota.cuota.restantes}</span>
            <span className="text-texto-secundario">de {cuota.cuota.limite} disponibles</span>
          </div>
          <div aria-hidden="true" className="my-2 h-1.5 rounded-full bg-borde">
            <div
              className="h-1.5 rounded-full bg-marca"
              style={{
                width: `${cuota.cuota.limite ? Math.round((cuota.cuota.restantes / cuota.cuota.limite) * 100) : 0}%`,
              }}
            />
          </div>
          <p className="text-meta text-texto-terciario">
            Se reinician a las 00:00. Una consulta que falla no se cuenta.
          </p>
        </>
      )}
    </section>
  );
}

function EstadoDelServicio({ servicio }: { servicio: EstadoServicio | null | "cargando" }) {
  return (
    <section aria-labelledby="titulo-servicio" className={cn(tarjeta, "p-4")}>
      <h2 id="titulo-servicio" className="mb-2 text-cuerpo font-semibold text-texto">
        Estado del servicio
      </h2>
      {servicio === "cargando" ? (
        <p role="status" className="text-texto-terciario">
          Cargando…
        </p>
      ) : servicio === null ? (
        <p role="alert" className="text-texto-secundario">
          No se pudo leer el estado del servicio.
        </p>
      ) : (
        <ul className="flex flex-col gap-2 text-cuerpo">
          <li className="flex items-center gap-2">
            <Check aria-hidden className="size-3.5 shrink-0 stroke-[1.75] text-exito" />
            <span>Analizador</span>
            <span className="ml-auto font-mono text-meta text-texto-terciario">motor {servicio.motor}</span>
          </li>
          <li className="flex items-center gap-2">
            <Check aria-hidden className="size-3.5 shrink-0 stroke-[1.75] text-exito" />
            <span>Asistente de IA</span>
            <span className="ml-auto font-mono text-meta text-texto-terciario">{servicio.ia.modelo}</span>
          </li>
          {servicio.entornoAislado ? (
            <li className="flex items-center gap-2">
              <Check aria-hidden className="size-3.5 shrink-0 stroke-[1.75] text-exito" />
              <span>Entorno aislado</span>
              <span className="ml-auto text-meta text-texto-terciario">disponible</span>
            </li>
          ) : (
            <li className="flex items-start gap-2 rounded-lg border border-aviso bg-aviso-suave p-2">
              <TriangleAlert aria-hidden className="mt-0.5 size-3.5 shrink-0 stroke-[1.75] text-aviso" />
              <span>
                <b className="font-medium">Entorno aislado no disponible.</b>
                <br />
                <span className="text-meta text-texto-secundario">
                  Las correcciones se proponen, pero no se pueden validar ni medir tiempos.
                </span>
              </span>
            </li>
          )}
        </ul>
      )}
    </section>
  );
}

function Accesos({ datos }: { datos: DatosInicio }) {
  const fila = "flex min-h-11 items-center gap-2.5 rounded-lg px-2 [&_svg]:size-4 [&_svg]:stroke-[1.75]";
  // Las reglas de negocio son por proyecto: se abren las del proyecto más reciente.
  const primero = datos.proyectos[0];
  return (
    <section aria-labelledby="titulo-accesos" className={cn(tarjeta, "p-2")}>
      <h2 id="titulo-accesos" className="mx-2 mt-2 mb-1 text-cuerpo font-semibold text-texto">
        Accesos
      </h2>
      {primero ? (
        <Link
          href={`/proyectos/${encodeURIComponent(primero.id)}/reglas`}
          className={cn(fila, "text-texto no-underline hover:bg-superficie-suave")}
        >
          <ListChecks aria-hidden /> Reglas de negocio
        </Link>
      ) : (
        <Proximamente className={fila}>
          <ListChecks aria-hidden /> Reglas de negocio
        </Proximamente>
      )}
      <Proximamente className={fila}>
        <BookOpen aria-hidden /> Cómo se usa Sentinels <span className="text-meta">(próximamente)</span>
      </Proximamente>
      <Proximamente className={fila}>
        <History aria-hidden /> Historial de análisis <span className="text-meta">(próximamente)</span>
      </Proximamente>
    </section>
  );
}

function ActividadReciente({ datos, ahora }: { datos: DatosInicio; ahora: Date }) {
  return (
    <section aria-labelledby="titulo-actividad" className={cn(tarjeta, "px-4 pt-2 pb-1")}>
      <h2 id="titulo-actividad" className="my-2 text-h3 font-semibold text-texto">
        Actividad reciente
      </h2>
      {datos.actividad.length === 0 ? (
        <p className="border-t border-borde py-2.5 text-texto-terciario">Todavía no hay actividad.</p>
      ) : (
        <ul>
          {datos.actividad.map((a) => (
            <li key={`${a.proyecto_id}-${a.creado_en}`} className="flex gap-3 border-t border-borde py-2.5">
              <div className="min-w-0 flex-1">
                <div className="font-medium text-texto">Análisis terminado</div>
                <div className="text-meta text-texto-terciario">
                  {a.proyecto} · {a.total} {a.total === 1 ? "hallazgo" : "hallazgos"}
                </div>
              </div>
              <span className="whitespace-nowrap text-meta text-texto-terciario">{fechaRelativa(a.creado_en, ahora)}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function ContenidoInicio({
  datos,
  cuota,
  servicio,
  ahora = new Date(),
}: {
  datos: DatosInicio;
  cuota: EstadoCuota | null;
  servicio: EstadoServicio | null | "cargando";
  ahora?: Date;
}) {
  const vacio = datos.total_proyectos === 0;
  return (
    <main className="mx-auto flex w-full max-w-[1240px] flex-col gap-4 px-4 py-4 sm:gap-6 sm:px-6 sm:py-8">
      <div className="flex flex-wrap items-end gap-4">
        <div className="min-w-[280px] flex-1">
          <h1 className="text-h1 font-semibold text-marca">Inicio</h1>
          {vacio ? null : <p className="mt-1 text-texto-secundario">{textoSubtitulo(datos, ahora)}</p>}
        </div>
        <div className="flex w-full flex-wrap gap-2 sm:w-auto">
          <Button asChild variant="secundario" className="hidden sm:inline-flex">
            <Link href="/proyectos">
              <Upload aria-hidden /> Subir código
            </Link>
          </Button>
          <Button asChild variant="primario" className="h-11 w-full sm:h-9 sm:w-auto">
            <Link href="/proyectos">
              <Plus aria-hidden /> Nuevo proyecto
            </Link>
          </Button>
        </div>
      </div>

      {vacio ? null : <TiraInicio datos={datos} />}

      <div className="flex flex-wrap items-start gap-4 sm:gap-6">
        {vacio ? (
          <section className={cn(tarjeta, "min-w-0 flex-[999_1_560px]")}>
            <Empty
              icono={FolderPlus}
              titulo="Crea tu primer proyecto"
              accion={
                <Button asChild variant="primario">
                  <Link href="/proyectos">
                    <Plus aria-hidden /> Nuevo proyecto
                  </Link>
                </Button>
              }
            >
              Sube un .zip, conecta un repositorio de GitHub o pega tu código para analizarlo.
            </Empty>
          </section>
        ) : (
          <ProyectosRecientes datos={datos} ahora={ahora} />
        )}

        <aside className="flex flex-[1_1_300px] flex-col gap-4">
          <CuotaInicio cuota={cuota} />
          <EstadoDelServicio servicio={servicio} />
          <Accesos datos={datos} />
        </aside>
      </div>

      {vacio ? null : <ActividadReciente datos={datos} ahora={ahora} />}
    </main>
  );
}
