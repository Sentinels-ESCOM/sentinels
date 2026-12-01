import http from "node:http";

export const HALLAZGOS_89 = Array.from({ length: 89 }, (_, i) => ({
  id: `H${String(i + 1).padStart(3, "0")}`,
  archivo: `api/tests/corpus/subdirectorio_muy_largo_profundo_de_prueba/modulo_analizado_${i + 1}.py`,
  linea: (i * 7) + 3,
  regla: i % 2 === 0 ? "ruff E501" : "regla propia except-sin-tipo",
  rf: i % 2 === 0 ? "RF-09" : "RF-12",
  severidad: i % 4 === 0 ? "alta" : i % 2 === 0 ? "media" : "baja",
  mensaje: `Mensaje de diagnostico con longitud considerable para comprobar el ancho en tabla densa sin provocar desbordamientos horizontales en columnas ni tarjetas [Caso #${i + 1}].`,
  instrumento: { nombre: "ruff", version: "0.15.1" },
  estado: "sin_validar",
  version_motor: "0.1.0"
}));

export function crearServidorSupabase() {
  return http.createServer((req, res) => {
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Allow-Headers", "*");
    res.setHeader("Access-Control-Allow-Methods", "*");
    res.setHeader("Content-Type", "application/json");

    if (req.method === "OPTIONS") {
      res.writeHead(204);
      return res.end();
    }

    if (req.url?.includes("/auth/v1/user") || req.url?.includes("/auth/v1/token")) {
      res.writeHead(200);
      return res.end(JSON.stringify({
        id: "usr-mock-1234",
        aud: "authenticated",
        role: "authenticated",
        email: "prueba@sentinels.test",
        user_metadata: { name: "Usuario de Prueba" },
        created_at: new Date().toISOString()
      }));
    }

    res.writeHead(200);
    res.end(JSON.stringify({}));
  });
}

export function crearMocksLocales() {
  const serverSupabase = crearServidorSupabase();

  const serverApi = http.createServer((req, res) => {
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Allow-Headers", "*");
    res.setHeader("Access-Control-Allow-Methods", "*");
    res.setHeader("Content-Type", "application/json");

    if (req.method === "OPTIONS") {
      res.writeHead(204);
      return res.end();
    }

    const url = req.url ?? "";

    if (url === "/cuota") {
      res.writeHead(200);
      return res.end(JSON.stringify({ usadas: 0, limite: 20, restantes: 20 }));
    }

    if (url === "/health") {
      res.writeHead(200);
      return res.end(JSON.stringify({
        motor: "0.1.0",
        ia: { proveedor: "gemini", modelo: "gemini-flash" },
        entorno_aislado: false
      }));
    }

    if (url === "/inicio") {
      res.writeHead(200);
      return res.end(JSON.stringify({
        total_proyectos: 0,
        ultimo_analisis_en: null,
        hallazgos: { "crítica": 0, alta: 0, media: 0, baja: 0 },
        proyectos: [],
        actividad: []
      }));
    }

    if (url === "/proyectos") {
      res.writeHead(200);
      return res.end(JSON.stringify([
        {
          id: "mock-proj-1234",
          nombre: "Proyecto Sintetico Con 89 Hallazgos",
          descripcion: "Proyecto de prueba para evaluacion de desbordamiento horizontal",
          creado_en: new Date().toISOString()
        }
      ]));
    }

    // Contrato v0.8: GET /proyectos/{id}/analisis devuelve una LISTA (historial de SP10-A12).
    if (req.method === "GET" && /\/proyectos\/[^/]+\/analisis(\?.*)?$/.test(url)) {
      res.writeHead(200);
      return res.end(JSON.stringify([{
        id: "aid-mock-89",
        proyecto_id: "mock-proj-1234",
        total: 89,
        por_severidad: { critica: 0, alta: 23, media: 44, baja: 22 },
        version_motor: "0.1.0",
        version_codigo: null,
        created_at: new Date().toISOString()
      }]));
    }

    if (url.includes("/analisis/ultimo") || url.includes("/analisis")) {
      res.writeHead(200);
      return res.end(JSON.stringify({
        analisis_id: "aid-mock-89",
        total: 89,
        por_severidad: { critica: 0, alta: 23, media: 44, baja: 22 },
        por_regla: { "ruff E501": 45, "regla propia except-sin-tipo": 44 },
        reglas_evaluadas: ["ruff E501", "regla propia except-sin-tipo"],
        version_motor: "0.1.0",
        creado_en: new Date().toISOString(),
        hallazgos: HALLAZGOS_89
      }));
    }

    if (url.includes("/archivos")) {
      res.writeHead(200);
      return res.end(JSON.stringify({
        archivos: [
          { ruta: "modulo_analizado_1.py", lineas: 120, analizable: true }
        ]
      }));
    }

    if (url.includes("/aceptacion-ia")) {
      res.writeHead(200);
      return res.end(JSON.stringify({
        vigente: true,
        proveedor: "gemini",
        uso_de_datos: "Pruebas de desbordamiento",
        otorgada_en: new Date().toISOString()
      }));
    }

    if (url.includes("/contexto")) {
      res.writeHead(200);
      return res.end(JSON.stringify({
        elementos: [
          { id: "E1", tipo: "regla_negocio", texto: "Regla de prueba sintetica para validacion de desbordamiento." }
        ]
      }));
    }

    res.writeHead(200);
    res.end(JSON.stringify({ status: "ok" }));
  });

  return { serverSupabase, serverApi };
}
