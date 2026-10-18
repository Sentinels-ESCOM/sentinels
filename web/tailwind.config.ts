import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        fondo: "#f8fafc",
        superficie: "#ffffff",
        borde: "#e2e8f0",
        texto: "#0f172a",
        "texto-secundario": "#64748b",
        marca: "#0f4c5c",
        "marca-hover": "#0b3945",
        acento: "#00b4d8",
        "acento-hover": "#0096c7",
        peligro: "#dc2626",
      },
    },
  },
  plugins: [],
};
export default config;