import type { NextConfig } from "next";
import paquete from "./package.json";

const nextConfig: NextConfig = {
  // El pie muestra la versión de la web (SP8-A31): sale de package.json, no se teclea.
  env: {
    NEXT_PUBLIC_VERSION_WEB: paquete.version,
  },
};

export default nextConfig;
