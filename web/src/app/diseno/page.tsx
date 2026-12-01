import type { Metadata } from "next";
import type { ReactNode } from "react";
import {
  ArrowRight,
  CircleAlert,
  CircleCheck,
  CircleX,
  ClipboardPaste,
  FileArchive,
  FileText,
  FolderPlus,
  GitBranch,
  Info,
  Loader2,
  SearchX,
  Sparkles,
  Trash2,
  TriangleAlert,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardAction, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { BadgeIa } from "@/components/sentinels/badge-ia";
import { BadgeSeveridad, type Severidad } from "@/components/sentinels/badge-severidad";
import { Barra } from "@/components/sentinels/barra";
import { BloqueCodigo } from "@/components/sentinels/bloque-codigo";
import { Empty } from "@/components/sentinels/empty";
import { Estado } from "@/components/sentinels/estado";
import { PaginaApp } from "@/components/sentinels/pagina-app";
import { ListaDetalle } from "@/components/sentinels/lista-detalle";
import { GraficaCategorias, GraficaSeveridad } from "@/components/sentinels/grafica-barras";
import { GraficaTendencia } from "@/components/sentinels/grafica-tendencia";
import { Procedencia } from "@/components/sentinels/procedencia";
import { MenuTema } from "@/components/sentinels/selector-tema";
import { TiraConteo } from "@/components/sentinels/tira-conteo";
import { DemoAceptacionIa, DemoBorrarProyecto, DemoEstadosSp8, DemoToasts } from "./demos";

export const metadata: Metadata = {
  title: "Muestrario del sistema de diseño",
  description: "Componentes y estados del sistema de diseño de Sentinels en claro y oscuro.",
};

// Muestrario del sistema de diseño v2 (design/sistema.md, design/componentes.md;
// ADR-0008). Componentes reales con datos ficticios: proyecto `control-escolar`,
// correos @example.com, modelo Gemini 3.5 Flash-Lite (ADR-0005). Sin API ni Supabase.
//
// Los estados hover / foco / activo se fijan con la clase que el componente aplica en
// ese estado, para poder verlos sin el puntero.

const MODELO = "gemini-3.5-flash-lite";

const ESTADOS_BOTON = ["normal", "hover", "foco visible", "activo", "deshabilitado", "cargando"] as const;

const FOCO = "outline-2 outline-offset-2 outline-foco";

const BOTONES: {
  variante: "primario" | "secundario" | "fantasma" | "destructivo";
  nombre: string;
  texto: string;
  cargando: string;
  icono?: ReactNode;
  hover: string;
  activo: string;
}[] = [
  {
    variante: "primario",
    nombre: "Primario",
    texto: "Analizar",
    cargando: "Analizando…",
    icono: <ArrowRight aria-hidden />,
    hover: "bg-(--boton-primario-fondo-hover)",
    activo: "bg-(--boton-primario-fondo-activo)",
  },
  {
    variante: "secundario",
    nombre: "Secundario",
    texto: "Cancelar",
    cargando: "Guardando…",
    hover: "bg-superficie-suave",
    activo: "bg-marca-suave",
  },
  {
    variante: "fantasma",
    nombre: "Fantasma",
    texto: "Explicar con IA",
    cargando: "Explicando…",
    icono: <Sparkles aria-hidden />,
    hover: "bg-superficie-suave",
    activo: "bg-marca-suave",
  },
  {
    variante: "destructivo",
    nombre: "Destructivo",
    texto: "Borrar proyecto",
    cargando: "Borrando…",
    icono: <Trash2 aria-hidden />,
    hover: "bg-(--boton-destructivo-fondo-hover)",
    activo: "bg-(--boton-destructivo-fondo-activo)",
  },
];

const HALLAZGOS: {
  archivo: string;
  linea: number;
  severidad: Severidad;
  regla: string;
  mensaje: string;
  instrumento: string;
  estado?: "hover" | "seleccionada";
}[] = [
  {
    archivo: "app/alumnos.py",
    linea: 42,
    severidad: "critica",
    regla: "RF-13 · B307",
    mensaje: "Uso de eval() con la calificación que captura el usuario",
    instrumento: "bandit 1.7.9",
  },
  {
    archivo: "app/db/consultas.py",
    linea: 88,
    severidad: "alta",
    regla: "RF-14",
    mensaje: "Consulta SQL armada con f-string a partir de la matrícula recibida",
    instrumento: "semgrep 1.85.0",
    estado: "hover",
  },
  {
    archivo: "app/calificaciones.py",
    linea: 118,
    severidad: "media",
    regla: "RF-12 · B110",
    mensaje: "except Exception: pass oculta cualquier error al guardar la calificación",
    instrumento: "bandit 1.7.9",
    estado: "seleccionada",
  },
  {
    archivo: "app/reportes/boletas_por_grupo_y_periodo_escolar_normalizadas.py",
    linea: 209,
    severidad: "baja",
    regla: "RF-09 · E501",
    mensaje: "Línea de 131 caracteres (límite: 99) en el armado de la boleta del periodo escolar",
    instrumento: "ruff 0.6.9",
  },
  {
    archivo: "app/alumnos.py",
    linea: 77,
    severidad: "media",
    regla: "RF-11",
    mensaje: "Función registrar_alumno con 64 líneas (límite: 50)",
    instrumento: "regla propia · RF-11",
  },
];

function Seccion({ titulo, nota, children }: { titulo: string; nota?: string; children: ReactNode }) {
  const id = titulo.toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, "-");
  return (
    <section aria-labelledby={id} className="flex flex-col gap-3">
      <h2 id={id} className="text-h2 font-semibold text-marca">
        {titulo}
      </h2>
      {/* Las notas van en texto-secundario: texto-suave nunca va sobre `fondo` (convenciones §8). */}
      {nota ? <p className="max-w-[72ch] text-cuerpo text-texto-secundario">{nota}</p> : null}
      {children}
    </section>
  );
}

function Panel({ className, ...props }: React.ComponentProps<"div">) {
  return <div className={cn("rounded-lg border border-borde bg-superficie p-4", className)} {...props} />;
}

function Leyenda({ children }: { children: ReactNode }) {
  return <span className="font-mono text-meta text-texto-suave">{children}</span>;
}

export default function DisenoPage() {
  return (
    <div className="min-h-dvh bg-fondo overflow-x-hidden">
      <Barra
        migas={[{ texto: "Proyectos", href: "/diseno" }, { texto: "control-escolar", href: "/diseno" }, { texto: "Análisis" }]}
        correo="arojas@example.com"
      />

      <main className="mx-auto flex max-w-[1280px] flex-col gap-10 px-4 py-8 md:px-8">
        <header className="flex flex-wrap items-start justify-between gap-4">
          <div className="flex flex-col gap-2">
            <h1 className="text-h1 font-semibold text-marca">Muestrario del sistema de diseño</h1>
            <p className="max-w-[72ch] text-cuerpo text-texto-secundario">
              Todos los componentes con sus estados de control y de datos. Medidas en{" "}
              <code className="font-mono text-codigo">design/sistema.md</code>; clases en{" "}
              <code className="font-mono text-codigo">design/componentes.md</code>. Mismo marcado en los dos modos: solo
              cambian los valores de los semánticos.
            </p>
          </div>
          <MenuTema />
        </header>

        <Seccion titulo="Button" nota="Pasa el puntero por la columna «normal» para ver el hover real.">
          <Panel className="overflow-x-auto">
            <table className="w-full min-w-[920px] border-separate border-spacing-x-3 border-spacing-y-2 text-left">
              <thead>
                <tr>
                  <th scope="col" className="w-28">
                    <span className="sr-only">Variante</span>
                  </th>
                  {ESTADOS_BOTON.map((e) => (
                    <th key={e} scope="col" className="font-mono text-meta font-normal text-texto-suave">
                      {e}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {BOTONES.map((b) => (
                  <tr key={b.variante}>
                    <th scope="row" className="text-cuerpo font-medium text-texto-secundario">
                      {b.nombre}
                    </th>
                    <td>
                      <Button variant={b.variante}>
                        {b.icono}
                        {b.texto}
                      </Button>
                    </td>
                    <td>
                      <Button variant={b.variante} className={b.hover} tabIndex={-1}>
                        {b.icono}
                        {b.texto}
                      </Button>
                    </td>
                    <td>
                      <Button variant={b.variante} className={FOCO} tabIndex={-1}>
                        {b.icono}
                        {b.texto}
                      </Button>
                    </td>
                    <td>
                      <Button variant={b.variante} className={b.activo} tabIndex={-1}>
                        {b.icono}
                        {b.texto}
                      </Button>
                    </td>
                    <td>
                      <Button variant={b.variante} disabled>
                        {b.icono}
                        {b.texto}
                      </Button>
                    </td>
                    <td>
                      <Button variant={b.variante} disabled aria-busy>
                        <Loader2 aria-hidden className="motion-safe:animate-spin" />
                        {b.cargando}
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="mt-4 flex flex-wrap items-center gap-6 border-t border-borde pt-4">
              <span className="flex items-center gap-3">
                <Leyenda>sm · 28 px</Leyenda>
                <Button size="sm">
                  Abrir
                  <ArrowRight aria-hidden />
                </Button>
              </span>
              <span className="flex w-64 items-center gap-3">
                <Leyenda>cuenta · 40 px</Leyenda>
                <Button variant="primario" size="cuenta">
                  Entrar
                </Button>
              </span>
              <span className="flex flex-wrap items-center gap-3 text-cuerpo">
                <Leyenda>enlace</Leyenda>
                <a href="#" className="font-medium">
                  ¿Olvidaste tu contraseña?
                </a>
                <a href="#" className="font-medium text-marca-hover">
                  Regístrate
                </a>
                <a href="#" className={cn("font-medium", FOCO, "rounded-xs")} tabIndex={-1}>
                  Inicia sesión
                </a>
              </span>
            </div>
          </Panel>
        </Seccion>

        <Seccion titulo="Input / Field">
          <Panel className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            <div className="grid gap-2">
              <Label htmlFor="m-nombre">Nombre del proyecto</Label>
              <Input id="m-nombre" placeholder="control-escolar" />
              <Leyenda>normal · placeholder texto-suave</Leyenda>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="m-url">URL del repositorio</Label>
              <Input id="m-url" defaultValue="https://github.com/arojas/control-escolar" className={FOCO} spellCheck={false} />
              <Leyenda>foco · anillo foco 2/2</Leyenda>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="m-correo">Correo electrónico</Label>
              <Input
                id="m-correo"
                type="email"
                defaultValue="arojas@example"
                aria-invalid
                aria-describedby="m-correo-error"
                spellCheck={false}
              />
              <p id="m-correo-error" className="flex items-center gap-1.5 text-meta font-medium text-error">
                <CircleAlert aria-hidden className="size-3.5 shrink-0 stroke-[1.75]" />
                Escribe un correo completo, por ejemplo arojas@example.com.
              </p>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="m-rama">Rama</Label>
              <Input id="m-rama" defaultValue="main" disabled />
              <Leyenda>deshabilitado</Leyenda>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="m-largo">Nombre del proyecto · dato largo</Label>
              <Input
                id="m-largo"
                defaultValue="control-escolar-secundaria-tecnica-numero-42-turno-vespertino-ciclo-2026-2027"
                title="control-escolar-secundaria-tecnica-numero-42-turno-vespertino-ciclo-2026-2027"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="m-contrasena" className="text-cuerpo-cuenta">
                Contraseña
              </Label>
              <Input id="m-contrasena" type="password" defaultValue="contrasena-de-ejemplo" className="h-10 text-cuerpo-cuenta" />
              <Leyenda>cuenta · 40 px / 16</Leyenda>
            </div>
            <div className="grid gap-2 md:col-span-2 xl:col-span-3">
              <Label htmlFor="m-contexto">Contexto del proyecto (opcional)</Label>
              <Textarea
                id="m-contexto"
                aria-describedby="m-contexto-ayuda"
                defaultValue="El sistema registra alumnos y calificaciones de una escuela. Una calificación no puede ser negativa ni mayor que 10 y cada alumno lleva una matrícula única."
              />
              <p id="m-contexto-ayuda" className="text-meta text-texto-suave">
                Reglas de negocio, requerimientos o casos de uso. El modelo los estructura y tú los revisas antes de analizar.
              </p>
            </div>
          </Panel>
        </Seccion>

        <Seccion titulo="Alert" nota="El texto del cuerpo siempre es texto; el estado lo dicen el borde, el ícono y el fondo.">
          <div className="grid gap-3 md:grid-cols-2">
            <Alert estado="exito">
              <CircleCheck aria-hidden />
              <AlertTitle>Análisis terminado</AlertTitle>
              <AlertDescription>Se encontraron 14 hallazgos en 23 archivos.</AlertDescription>
            </Alert>
            <Alert estado="aviso">
              <TriangleAlert aria-hidden />
              <AlertTitle>3 archivos no se procesarán</AlertTitle>
              <AlertDescription>Solo se analizan archivos .py. Se omitieron README.md, logo.png y datos.csv.</AlertDescription>
            </Alert>
            <Alert estado="error">
              <CircleX aria-hidden />
              <AlertDescription>
                No pudimos conectar con el servicio; intenta de nuevo.
                <Button size="sm">Reintentar</Button>
              </AlertDescription>
            </Alert>
            <Alert estado="info">
              <Info aria-hidden />
              <AlertDescription>Si el correo está registrado, recibirás un enlace para restablecer tu contraseña.</AlertDescription>
            </Alert>
          </div>
        </Seccion>

        <Seccion titulo="Badge de severidad · Badge [IA] · Procedencia">
          <Panel className="grid gap-6 md:grid-cols-3">
            <div className="flex flex-col gap-3">
              <Leyenda>severidad (RN-02) · texto + muescas + color</Leyenda>
              <div className="flex flex-wrap gap-2">
                <BadgeSeveridad nivel="critica" />
                <BadgeSeveridad nivel="alta" />
                <BadgeSeveridad nivel="media" />
                <BadgeSeveridad nivel="baja" />
              </div>
              <p className="text-meta text-texto-suave">Fondo propio: cumple sobre fila hover y seleccionada. Nunca sobre fondo.</p>
            </div>
            <div className="flex flex-col gap-3">
              <Leyenda>[IA] · sólido = validada · discontinuo = no</Leyenda>
              <div className="flex flex-wrap gap-2">
                <BadgeIa estado="validada" />
                <BadgeIa estado="sin-validar" />
                <BadgeIa estado="descartada" />
                <BadgeIa estado="sin-explicacion" />
              </div>
              <BadgeIa estado="sin-validar" modelo={MODELO} />
            </div>
            <div className="flex flex-col gap-3">
              <Leyenda>sello de procedencia (firma)</Leyenda>
              <Procedencia origen="regla">ruff 0.6.9 · N802 · detectado por regla</Procedencia>
              <Procedencia origen="ia">[IA] {MODELO} · sin validar</Procedencia>
            </div>
          </Panel>
        </Seccion>

        <div className="grid gap-10 lg:grid-cols-2">
          <Seccion titulo="Card">
            <Card>
              <CardHeader>
                <CardTitle>Archivos</CardTitle>
                <CardAction>
                  <span className="text-cuerpo text-texto-terciario tabular-nums">23 archivos .py · 2,814 líneas</span>
                </CardAction>
              </CardHeader>
              <CardContent className="flex flex-col gap-2">
                <p className="text-cuerpo text-texto-secundario">
                  Cabecera de 48 px con borde inferior, cuerpo de 16. Sin sombra: la tarjeta se separa del fondo por el cambio de
                  superficie y el borde de 1 px.
                </p>
                <Leyenda>radio 12 · borde de 1 px</Leyenda>
              </CardContent>
            </Card>
          </Seccion>

          <Seccion titulo="Tabs">
            <Panel>
              <Tabs defaultValue="zip">
                <TabsList aria-label="Origen del código">
                  <TabsTrigger value="zip">
                    <FileArchive aria-hidden />
                    Archivo zip
                  </TabsTrigger>
                  <TabsTrigger value="github">
                    <GitBranch aria-hidden />
                    GitHub
                  </TabsTrigger>
                  <TabsTrigger value="pegar">
                    <ClipboardPaste aria-hidden />
                    Pegar código
                  </TabsTrigger>
                  <TabsTrigger value="contexto" disabled>
                    <FileText aria-hidden />
                    Contexto
                  </TabsTrigger>
                </TabsList>
                <TabsContent value="zip" className="text-cuerpo text-texto-secundario">
                  Sube un .zip con el código Python del proyecto.
                </TabsContent>
                <TabsContent value="github" className="text-cuerpo text-texto-secundario">
                  Pega la URL de un repositorio público de GitHub.
                </TabsContent>
                <TabsContent value="pegar" className="text-cuerpo text-texto-secundario">
                  Pega el contenido de un archivo .py.
                </TabsContent>
              </Tabs>
              <p className="mt-4 text-meta text-texto-suave">
                activa · barra 2 px acento-fuerte · hover · texto · foco · anillo interior · deshabilitada · texto-suave
              </p>
            </Panel>
          </Seccion>
        </div>

        <Seccion
          titulo="Table densa · 32 px"
          nota="Fila 1 normal · fila 2 hover · fila 3 seleccionada · fila 4 dato más largo, truncado con title · cabecera fija. La columna Instrumento siempre lleva valor."
        >
          <div className="overflow-hidden rounded-lg border border-borde">
            <Table className="table-fixed">
              <TableHeader>
                <TableRow className="hover:bg-transparent">
                  <TableHead className="w-[30%]">Archivo:línea</TableHead>
                  <TableHead className="w-28" aria-sort="descending">
                    Severidad ↓
                  </TableHead>
                  <TableHead className="w-32">Regla</TableHead>
                  <TableHead>Hallazgo</TableHead>
                  <TableHead className="w-56">Instrumento</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {HALLAZGOS.map((h) => {
                  const ubicacion = `${h.archivo}:${h.linea}`;
                  return (
                    <TableRow
                      key={ubicacion}
                      data-state={h.estado === "seleccionada" ? "selected" : undefined}
                      className={h.estado === "hover" ? "bg-superficie-suave" : undefined}
                    >
                      <TableCell className="font-mono text-codigo" title={ubicacion}>
                        <span className="flex min-w-0">
                          <span className="truncate">{h.archivo}</span>
                          <span className="shrink-0 text-texto-terciario">:{h.linea}</span>
                        </span>
                      </TableCell>
                      <TableCell>
                        <BadgeSeveridad nivel={h.severidad} />
                      </TableCell>
                      <TableCell className="truncate font-mono text-codigo text-texto-secundario" title={h.regla}>
                        {h.regla}
                      </TableCell>
                      <TableCell className="truncate" title={h.mensaje}>
                        {h.mensaje}
                      </TableCell>
                      <TableCell title={h.instrumento}>
                        <Procedencia origen="regla">{h.instrumento}</Procedencia>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>

          <div className="grid gap-4 lg:grid-cols-3">
            <Panel className="flex flex-col gap-2" aria-busy>
              <Leyenda>cargando · Skeleton de 32 px</Leyenda>
              <span className="sr-only">Cargando hallazgos…</span>
              {[0, 1, 2, 3].map((i) => (
                <Skeleton key={i} className="h-8" />
              ))}
            </Panel>
            <Panel>
              <Empty
                icono={SearchX}
                titulo="Ningún hallazgo con estos filtros"
                accion={<Button variant="fantasma">Quitar filtros</Button>}
              >
                Hay 14 hallazgos en el análisis; los filtros activos los ocultan todos.
              </Empty>
            </Panel>
            <Panel>
              <Alert estado="error">
                <CircleX aria-hidden />
                <AlertDescription>
                  No pudimos conectar con el servicio; intenta de nuevo.
                  <Button size="sm">Reintentar</Button>
                </AlertDescription>
              </Alert>
            </Panel>
          </div>
        </Seccion>

        <Seccion
          titulo="Dialog / AlertDialog"
          nota="Se abren de verdad: el velo, la entrada de 220 ms y el foco inicial son los del componente. En «Borrar», el foco empieza en «Cancelar»."
        >
          <Panel className="flex flex-wrap gap-3">
            <DemoBorrarProyecto />
            <DemoAceptacionIa />
          </Panel>
        </Seccion>

        <div className="grid gap-10 lg:grid-cols-3">
          <Seccion titulo="Skeleton">
            <Panel className="flex flex-col gap-3">
              <Skeleton className="h-6 w-2/3" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-5/6" />
              <p className="text-meta text-texto-suave">Estático (sin pulso). Mismas alturas que el contenido real.</p>
            </Panel>
          </Seccion>

          <Seccion titulo="Empty">
            <Panel>
              <Empty
                icono={FolderPlus}
                titulo="Aún no tienes proyectos"
                accion={
                  <Button variant="primario">
                    <FolderPlus aria-hidden />
                    Nuevo proyecto
                  </Button>
                }
              >
                Crea uno para subir tu código Python.
              </Empty>
            </Panel>
          </Seccion>

          <Seccion titulo="Toast">
            <Panel className="flex flex-col gap-3">
              <DemoToasts />
              <p className="text-meta text-texto-suave">Abajo a la derecha · 4 s. Los errores no van en toast.</p>
            </Panel>
          </Seccion>
        </div>

        <Seccion titulo="Piezas propias: barra, tira de conteo, bloque de código">
          <div className="overflow-hidden rounded-lg">
            <Barra
              migas={[{ texto: "Proyectos", href: "/diseno" }, { texto: "control-escolar", href: "/diseno" }, { texto: "Análisis" }]}
              correo="arojas@example.com"
            />
          </div>
          <TiraConteo
            conteos={{ critica: 1, alta: 4, media: 4, baja: 5 }}
            seleccion={["critica"]}
            resumen="14 hallazgos · 12 reglas evaluadas"
          />
          <BloqueCodigo
            etiqueta="app/calificaciones.py, líneas 116 a 119, y el cambio propuesto"
            severidad="media"
            lineas={[
              { numero: 116, texto: "    try:" },
              { numero: 117, texto: "        guardar_calificacion(alumno, nota)" },
              { numero: 118, texto: "    except Exception:", resaltada: true },
              { numero: 119, texto: "        pass", resaltada: true },
            ]}
            diff={[
              { tipo: "-", texto: "  except Exception:" },
              { tipo: "+", texto: "  except ValueError as error:" },
            ]}
          />
        </Seccion>

        <Seccion
          titulo="Catálogo de estados del dominio"
          nota="Rectángulo con muescas = severidad · ícono + texto = estado · [IA] = resultado del modelo · relleno turquesa = acción."
        >
          <Panel className="grid gap-4">
            <FilaEstados titulo="Análisis · ícono circular">
              <Estado estado="en-cola" />
              <Estado estado="analizando" />
              <Estado estado="terminado" />
              <Estado estado="con-errores" />
              <Estado estado="cancelado" />
            </FilaEstados>
            <FilaEstados titulo="Explicación [IA] · corchetes + trazo">
              <BadgeIa estado="validada" />
              <BadgeIa estado="sin-validar" />
              <BadgeIa estado="descartada" />
              <BadgeIa estado="sin-explicacion" />
            </FilaEstados>
            <FilaEstados titulo="Aceptación de IA · escudo">
              <Estado estado="sin-aceptar" />
              <Estado estado="aceptada" />
              <Estado estado="revocada" detalle="el 12 oct 2026" />
            </FilaEstados>
            <FilaEstados titulo="Carga de archivo · ícono de archivo">
              <Estado estado="aceptado" />
              <Estado estado="no-analizado" detalle="logo.png no es .py" />
              <Estado estado="rechazado" detalle="boletas-completas.zip pesa 14 MB; el límite es 10 MB" />
            </FilaEstados>
            <FilaEstados titulo="Mismo rojo, tres formas">
              <BadgeSeveridad nivel="critica" />
              <Estado estado="rechazado" />
              <span className="inline-flex items-center gap-1.5 text-meta font-medium text-error">
                <CircleX aria-hidden className="size-3.5 stroke-[1.75]" />
                Alert de error
              </span>
            </FilaEstados>
          </Panel>
        </Seccion>

        <Seccion titulo="Gráficas">
          <div className="grid gap-4 lg:grid-cols-2">
            <Panel>
              <GraficaSeveridad
                titulo="Hallazgos por severidad"
                conteos={{ critica: 1, alta: 4, media: 4, baja: 5 }}
                nota="Única gráfica con colores de severidad: el dato es la severidad. Lleva el nombre y las muescas."
              />
            </Panel>
            <Panel>
              <GraficaCategorias
                titulo="Hallazgos por grupo de reglas"
                datos={[
                  { etiqueta: "Buenas prácticas", valor: 8 },
                  { etiqueta: "Seguridad", valor: 5 },
                  { etiqueta: "Eficiencia", valor: 1 },
                ]}
                nota="RF-07–12 · RF-13–17 · RF-18. Barras horizontales desde cero, etiqueta directa."
              />
            </Panel>
            <Panel>
              <GraficaTendencia
                titulo="Hallazgos por análisis · control-escolar"
                puntos={[
                  { etiqueta: "14 sep", valor: 31 },
                  { etiqueta: "21 sep", valor: 26 },
                  { etiqueta: "28 sep", valor: 22 },
                  { etiqueta: "5 oct", valor: 17 },
                  { etiqueta: "12 oct", valor: 14 },
                ]}
                nota="Una serie: título, sin leyenda. grafica-1."
              />
            </Panel>
            <Panel className="flex flex-col gap-3">
              <h3 className="text-h3 font-semibold text-texto">Paleta</h3>
              <Leyenda>categórica · grafica-1…5</Leyenda>
              <div className="flex gap-1.5" aria-hidden="true">
                {["bg-grafica-1", "bg-grafica-2", "bg-grafica-3", "bg-grafica-4", "bg-grafica-5"].map((c) => (
                  <span key={c} className={cn("h-7 flex-1 rounded-sm", c)} />
                ))}
              </div>
              <Leyenda>secuencial · grafica-sec-1…5</Leyenda>
              <div className="flex text-meta font-semibold tabular-nums">
                {[
                  ["bg-grafica-sec-1 text-texto", 2],
                  ["bg-grafica-sec-2 text-texto", 5],
                  ["bg-grafica-sec-3 text-texto", 9],
                  ["bg-grafica-sec-4 text-superficie", 14],
                  ["bg-grafica-sec-5 text-superficie", 21],
                ].map(([clase, n]) => (
                  <span key={String(n)} className={cn("flex h-7 flex-1 items-center justify-center", String(clase))}>
                    {n}
                  </span>
                ))}
              </div>
            </Panel>
          </div>
        </Seccion>

        <Seccion
          titulo="Selector de modo · menú del usuario"
          nota="«Sistema» sigue prefers-color-scheme y es el valor por defecto. La elección se guarda en sentinels-tema; next-themes la aplica antes de pintar, sin parpadeo. El cambio de modo no se anima. El selector vive en «Ajustes»; este botón «Tema» solo demuestra el componente."
        >
          <div>
            <MenuTema />
          </div>
        </Seccion>

        <Seccion
          titulo="Primitivas de maquetación (SP6-A12)"
          nota="PaginaApp (ancho controlado lista/formulario/tablero) y ListaDetalle (dos columnas con minmax(0,...) y colapso en móvil)."
        >
          <Panel className="space-y-4">
            <PaginaApp ancho="formulario" className="p-0 space-y-3">
              <div className="rounded border border-borde p-3 bg-superficie">
                <span className="text-meta font-semibold text-texto-secundario block mb-2">
                  Ejemplo ListaDetalle dentro de PaginaApp (ancho=&quot;formulario&quot;)
                </span>
                <ListaDetalle
                  lista={
                    <div className="rounded border border-borde p-3 bg-superficie-suave text-cuerpo text-texto">
                      Columna Lista (minmax(0, 2fr))
                    </div>
                  }
                  detalle={
                    <div className="rounded border border-borde p-3 bg-superficie-suave text-cuerpo text-texto">
                      Columna Detalle (minmax(0, 1fr))
                    </div>
                  }
                />
              </div>
            </PaginaApp>
          </Panel>
        </Seccion>

        <Seccion
          titulo="Estados SP8"
          nota="Progreso, conexión y errores del diseño de SP8. Cada muestra tiene un ancla para facilitar las capturas."
        >
          <DemoEstadosSp8 />
        </Seccion>
      </main>
    </div>
  );
}

function FilaEstados({ titulo, children }: { titulo: string; children: ReactNode }) {
  return (
    <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
      <span className="w-full font-mono text-meta text-texto-suave lg:w-64">{titulo}</span>
      {children}
    </div>
  );
}
