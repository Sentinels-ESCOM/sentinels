// node tokens/generar-globals.mjs  →  reescribe web/src/app/globals.css desde los tres JSON (sin dependencias).
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
const leer = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url), "utf8"));
function generar(prim, claro, oscuro) {
  const out = [];
  const ref = (v) => typeof v === "string" && v.startsWith("{") ? v.slice(1, -1).split(".") : null;
  const cssRef = (v) => {
    const r = ref(v); if (!r) return v;
    if (r[0] === "color") return "var(--" + r.slice(1).join("-") + ")";
    if (r[0] === "semantico") return "var(--color-" + r[1] + ")";
    const t = r.reduce((o, k) => o[k], prim).$value;
    if (t && t.unit) return t.value + t.unit;
    if (Array.isArray(t)) return "cubic-bezier(" + t.join(", ") + ")";
    return t;
  };
  const sombra = (arr) => arr.map((s) => [s.offsetX, s.offsetY, s.blur, s.spread, cssRef(s.color)].join(" ")).join(", ");
  out.push("/* Generado por tokens/generar-globals.mjs desde tokens/*.json. No editar a mano: edita los JSON y regenera. */");
  out.push('@import "tailwindcss";', '@import "tw-animate-css";', "");
  out.push('@custom-variant oscuro (&:where([data-tema="oscuro"], [data-tema="oscuro"] *));', "");
  out.push("/* 1 · Primitivas: único lugar con hex. Fuera de @theme a propósito: no generan utilidades (bg-petroleo-800 no existe). */", ":root {");
  for (const [g, pasos] of Object.entries(prim.color)) {
    if (g.startsWith("$")) continue;
    out.push("  " + Object.entries(pasos).filter(([k]) => !k.startsWith("$")).map(([k, t]) => "--" + g + "-" + k + ": " + t.$value + ";").join(" "));
  }
  for (const [k, t] of Object.entries(claro.movimiento)) if (k.startsWith("duracion")) out.push("  --" + k + ": " + cssRef(t.$value) + ";");
  out.push("}", "");
  out.push("/* 2 · Semánticos (modo claro = base). «static»: Tailwind v4 emite solo las variables usadas; sin static, los alias del puente quedarían sin valor. Lo único que consumen las pantallas: bg-fondo, text-texto, border-borde-control… */", "@theme static {");
  for (const [n, t] of Object.entries(claro.color)) if (!n.startsWith("$")) out.push("  --color-" + n + ": " + cssRef(t.$value) + ";");
  for (const [rol, t] of Object.entries(claro.texto)) {
    const v = t.$value; out.push("  --text-" + rol + ": " + cssRef(v.fontSize) + "; --text-" + rol + "--line-height: " + v.lineHeight + ";" + (v.letterSpacing ? " --text-" + rol + "--letter-spacing: " + v.letterSpacing + ";" : ""));
  }
  out.push("  --radius-sm: " + cssRef("{radio.sm}") + "; --radius-md: " + cssRef("{radio.md}") + "; --radius-lg: " + cssRef("{radio.lg}") + "; --radius-xl: " + cssRef("{radio.lg}") + ";");
  out.push("  --shadow-2xs: 0 0 #0000; --shadow-xs: 0 0 #0000; --shadow-sm: 0 0 #0000;");
  out.push("  --shadow-capa: " + sombra(claro.sombra.capa.$value) + ";");
  out.push("  --shadow-md: var(--shadow-capa); --shadow-lg: var(--shadow-capa);");
  for (const [k, t] of Object.entries(claro.movimiento)) if (k.startsWith("ease")) out.push("  --" + k + ": " + cssRef(t.$value) + ";");
  out.push("  --default-transition-duration: var(--duracion-rapida);", "  --default-transition-timing-function: var(--ease-marca);", "}", "");
  out.push("/* 3 · Modo oscuro: mismos nombres, otra luminosidad. Lo pone next-themes en <html data-tema=\"oscuro\">. */", '[data-tema="oscuro"] {', "  color-scheme: dark;");
  for (const [n, t] of Object.entries(oscuro.color)) if (!n.startsWith("$")) out.push("  --color-" + n + ": " + cssRef(t.$value) + ";");
  out.push("  --shadow-capa: " + sombra(oscuro.sombra.capa.$value) + ";", "}", "");
  out.push("/* 4 · Componente: solo donde hace falta desacoplar. Se usan como bg-(--boton-primario-fondo). */", ":root {");
  for (const [n, t] of Object.entries(claro.componente)) if (!n.startsWith("$")) out.push("  --" + n + ": " + cssRef(t.$value) + ";");
  out.push("}", "");
  out.push("/* Fuentes: next/font pone --fuente-interfaz y --fuente-codigo en <html>. El respaldo evita Times New Roman. */", "@theme inline {");
  out.push("  --font-sans: var(--fuente-interfaz, ui-sans-serif), ui-sans-serif, system-ui, sans-serif;");
  out.push('  --font-mono: var(--fuente-codigo, ui-monospace), ui-monospace, "Cascadia Mono", Menlo, monospace;', "}", "");
  out.push("/* 5 · Puente a shadcn/ui (nombres que shadcn exige → semánticos en español) */", ":root {");
  const puente = { radius: "0.5rem", background: "fondo", foreground: "texto", card: "superficie", "card-foreground": "texto", popover: "superficie-elevada", "popover-foreground": "texto", primary: "acento", "primary-foreground": "texto-sobre-acento", secondary: "superficie", "secondary-foreground": "marca", muted: "superficie-suave", "muted-foreground": "texto-suave", accent: "superficie-suave", "accent-foreground": "texto", destructive: "error-relleno", border: "borde", input: "borde-control", ring: "foco", "chart-1": "grafica-1", "chart-2": "grafica-2", "chart-3": "grafica-3", "chart-4": "grafica-4", "chart-5": "grafica-5" };
  for (const [k, v] of Object.entries(puente)) out.push("  --" + k + ": " + (k === "radius" ? v : "var(--color-" + v + ")") + ";");
  out.push("}", "@theme inline {");
  for (const k of Object.keys(puente)) if (k !== "radius") out.push("  --color-" + k + ": var(--" + k + ");");
  out.push("}", "");
  out.push("@layer base {", "  * { @apply border-borde; }", "  html { color-scheme: light; -webkit-font-smoothing: antialiased; }", "  body { @apply bg-fondo text-texto font-sans text-cuerpo; }", "  :focus-visible { outline: 2px solid var(--color-foco); outline-offset: 2px; }", "  h1, h2, h3 { text-wrap: balance; }", "  p { text-wrap: pretty; }", "  a { color: var(--color-marca); text-decoration: underline; text-underline-offset: 4px; }", "  a:hover { color: var(--color-marca-hover); }", "  @media (prefers-reduced-motion: reduce) {", '    [data-slot="dialog-content"], [data-slot="alert-dialog-content"] { --tw-enter-scale: 1; --tw-exit-scale: 1; }', "  }", "}");
  return out.join("\n") + "\n";
}
const destino = process.argv[2] ?? fileURLToPath(new URL("../../web/src/app/globals.css", import.meta.url));
writeFileSync(destino, generar(leer("./primitivas.json"), leer("./semanticos.claro.json"), leer("./semanticos.oscuro.json")));
console.log("globals.css generado en " + destino);
