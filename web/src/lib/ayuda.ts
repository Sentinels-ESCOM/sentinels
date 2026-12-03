// S043-P2: texto de /ayuda («Cómo se usa Sentinels»). Los límites son los de la API (ADR-0006, ADR-0003, RN-04).

export const PASOS: { titulo: string; texto: string }[] = [
  {
    titulo: "Crea un proyecto",
    texto: "En Proyectos, pulsa «Nuevo proyecto» y ponle nombre. Un proyecto agrupa el código que vas a analizar.",
  },
  {
    titulo: "Sube tu código",
    texto:
      "Entra al proyecto y sube un archivo .zip con tu código Python, o conecta tu cuenta de GitHub y elige un repositorio.",
  },
  {
    titulo: "Analiza",
    texto:
      "Pulsa «Analizar código». El motor revisa buenas prácticas, seguridad básica y optimizaciones sin ejecutar tu código.",
  },
  {
    titulo: "Revisa los hallazgos",
    texto:
      "El tablero lista cada hallazgo con su archivo, línea, regla y severidad. Puedes filtrar y abrir el detalle de cada uno.",
  },
  {
    titulo: "Pide una explicación o una alternativa",
    texto:
      "Para un hallazgo, la IA explica el problema y propone cambios que tú revisas. Antes de usarla se te pide aceptar el envío del código al proveedor; nada se aplica solo.",
  },
];

export const LIMITES: string[] = [
  "Solo se analiza código Python.",
  "El .zip admite hasta 5 MB, 200 archivos y 20 MB ya descomprimido.",
  "La IA tiene una cuota diaria de consultas por usuario; la barra superior muestra cuántas te quedan.",
  "Las correcciones se proponen y se revisan; la ejecución aislada no está activa en esta versión (ADR-0003).",
  "La IA puede equivocarse: lo que propone queda marcado «sin validar» hasta que lo revisas.",
];
