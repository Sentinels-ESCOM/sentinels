import Link from "next/link";
import { Button } from "@/components/ui/button";
import { BadgeSeveridad } from "@/components/sentinels/badge-severidad";
import { BarraPublica } from "@/components/sentinels/barra-publica";
import { Pie } from "@/components/sentinels/pie";

// Portada pública (design/pantallas/sp08/README.md §7, imagenes/portada.png). Qué hace, «Cómo
// funciona» en 3 pasos, «Qué revisa» (cuatro ejes) y un hallazgo de ejemplo con la firma de
// procedencia. Sin cifras inventadas. Con sesión no se ve: app/page.tsx redirige a /inicio.
// SP9-A22: el cuarto eje, reglas de negocio y requerimientos (profesora, 17-nov). Dice lo que el
// sistema hace (lista que la persona revisa y líneas relacionadas), no que garantice que se cumplen.

const PASOS = [
  { titulo: "Sube tu código", texto: "Un .zip, un repositorio de GitHub o el texto pegado. Solo Python." },
  {
    titulo: "Se revisa con reglas",
    texto: "ruff, bandit y semgrep marcan archivo, línea, regla y gravedad. Siempre dice qué lo detectó.",
  },
  {
    titulo: "La IA explica; tú decides",
    texto: "Pide una explicación o una corrección. Lo que propone la IA va marcado y nunca se aplica solo.",
  },
];

const EJES = [
  { eje: "Buenas prácticas", texto: "Nombres, docstrings, complejidad, imports sin usar, líneas largas." },
  { eje: "Seguridad", texto: "Contraseñas en el código, SQL armado con texto, eval, aleatorios inseguros." },
  {
    eje: "Optimización",
    texto: "Ciclos y estructuras que se pueden hacer mejor, con el tiempo antes y después cuando se puede medir.",
  },
  {
    eje: "Reglas de negocio y requerimientos",
    texto:
      "Lee las reglas de negocio y los requerimientos funcionales que escribes en lenguaje natural, los ordena en una lista que tú revisas y, con IA, señala las líneas de tu código relacionadas con una regla.",
  },
];

function HallazgoEjemplo() {
  return (
    <figure className="m-0 min-w-0 flex-[1_1_420px]">
      <div className="overflow-hidden rounded-xl border border-borde bg-superficie">
        <div className="flex items-center gap-2 border-b border-borde px-3 py-2.5">
          <BadgeSeveridad nivel="critica" />
          <span className="font-mono text-meta text-texto-terciario">inventario.py:11 · S608</span>
        </div>
        <p className="p-3 font-semibold text-texto">Consulta SQL armada con texto del usuario</p>
        <div className="overflow-x-auto bg-codigo-fondo py-2.5 font-mono text-codigo">
          <div className="flex h-5 bg-codigo-linea-resaltada">
            <span className="w-10 shrink-0 pr-3 text-right text-codigo-numero">11</span>
            <span className="whitespace-pre text-codigo-texto">
              {`consulta = f"SELECT * FROM productos WHERE nombre = '{nombre}'"`}
            </span>
          </div>
          <div className="flex h-5">
            <span className="w-10 shrink-0 pr-3 text-right text-codigo-numero">12</span>
            <span className="whitespace-pre text-codigo-texto">return cur.execute(consulta).fetchall()</span>
          </div>
        </div>
        {/* Firma de procedencia: trazo discontinuo = lo propuso la IA (sistema.md §7). */}
        <div className="m-3 rounded-lg border border-dashed border-aviso p-3">
          <span className="font-mono text-meta text-aviso">[IA]</span>{" "}
          <span className="text-texto-secundario">
            Usa parámetros: <span className="font-mono">{`execute("… WHERE nombre = ?", (nombre,))`}</span>.
          </span>
        </div>
      </div>
      <figcaption className="mt-2 text-meta text-texto-terciario">
        Ejemplo de un hallazgo. Trazo continuo: lo detectó una regla. Trazo discontinuo: lo propuso la IA.
      </figcaption>
    </figure>
  );
}

export function Portada() {
  return (
    <div className="flex min-h-dvh flex-col bg-fondo">
      <BarraPublica />
      <main className="flex-1">
        <section className="border-b border-borde bg-superficie">
          <div className="mx-auto flex max-w-[1240px] flex-wrap items-center gap-12 px-6 py-16">
            <div className="min-w-0 flex-[1_1_440px]">
              <p className="mb-3 font-mono text-meta text-texto-terciario">Analizador de código Python asistido por IA</p>
              {/* 40/48 px del diseño: la escala de tokens termina en h1 (24) y cifra (29). */}
              <h1 className="text-[40px]/[48px] font-semibold tracking-[-0.02em] text-balance text-marca">
                Revisa tu código Python antes de entregarlo.
              </h1>
              <p className="mt-4 max-w-[56ch] text-cuerpo-cuenta text-texto-secundario">
                Sentinels encuentra problemas de buenas prácticas, seguridad y rendimiento, te dice en qué archivo y
                línea están, y te ayuda a corregirlos sin ejecutar tu código fuera de un entorno aislado.
              </p>
              <div className="mt-6 flex flex-wrap gap-3">
                <Button asChild variant="primario" className="h-11 px-5 text-cuerpo-cuenta font-semibold">
                  <Link href="/registro">Crear cuenta gratis</Link>
                </Button>
                <Button asChild variant="secundario" className="h-11 px-5 text-cuerpo-cuenta text-texto">
                  <Link href="/entrar">Ya tengo cuenta</Link>
                </Button>
              </div>
            </div>
            <HallazgoEjemplo />
          </div>
        </section>

        <section aria-labelledby="titulo-como" className="mx-auto max-w-[1240px] px-6 py-12">
          <h2 id="titulo-como" className="mb-6 text-h2 font-semibold text-marca">
            Cómo funciona
          </h2>
          <ol className="flex flex-wrap gap-8">
            {PASOS.map((paso, i) => (
              <li key={paso.titulo} className="flex flex-[1_1_240px] gap-3">
                <span className="flex size-7 flex-none items-center justify-center rounded-full border border-marca font-mono font-medium text-marca">
                  {i + 1}
                </span>
                <div>
                  <h3 className="mt-0.5 mb-1 text-h3 font-semibold text-texto">{paso.titulo}</h3>
                  <p className="text-texto-secundario">{paso.texto}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>

        <section id="que-revisa" aria-labelledby="titulo-que" className="mx-auto max-w-[1240px] px-6 pb-16">
          <h2 id="titulo-que" className="mb-4 text-h2 font-semibold text-marca">
            Qué revisa
          </h2>
          <div className="overflow-hidden rounded-xl border border-borde bg-superficie">
            <table className="w-full border-collapse">
              <tbody>
                {EJES.map(({ eje, texto }, i) => (
                  <tr key={eje} className={i > 0 ? "border-t border-borde" : undefined}>
                    <th scope="row" className="p-3 text-left align-top font-semibold text-texto sm:whitespace-nowrap">
                      {eje}
                    </th>
                    <td className="p-3 text-texto-secundario">{texto}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
      <Pie />
    </div>
  );
}
