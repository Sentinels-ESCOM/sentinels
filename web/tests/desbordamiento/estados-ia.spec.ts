import http from "node:http";
import { expect, test, type Page, type Route } from "@playwright/test";
import { TEXTO_DESPERTANDO } from "../../src/lib/servidor-dormido";

const API_ORIGIN = "http://localhost:8000";
const PROYECTO_ID = "mock-proj-1234";
const ANALISIS_ID = "aid-estados-ia";
const HALLAZGO_ID = "hallazgo-estados-ia";
const TEXTO_503 =
  "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.";

const hallazgo = {
  id: HALLAZGO_ID,
  archivo: "src/ejemplo.py",
  linea: 12,
  regla: "ruff E501",
  rf: "RF-09",
  severidad: "media",
  mensaje: "La entrada debe normalizarse antes de usarla.",
  instrumento: { nombre: "ruff", version: "0.15.1" },
  estado: "detectado por regla",
  version_motor: "0.1.0",
};

const analisis = {
  analisis_id: ANALISIS_ID,
  total: 1,
  por_severidad: { critica: 0, alta: 0, media: 1, baja: 0 },
  por_regla: { "ruff E501": 1 },
  reglas_evaluadas: ["ruff E501"],
  version_motor: "0.1.0",
  creado_en: "2026-11-14T20:00:00.000Z",
  hallazgos: [hallazgo],
};

const respuestaInicio = {
  total_proyectos: 0,
  ultimo_analisis_en: null,
  hallazgos: { crítica: 0, alta: 0, media: 0, baja: 0 },
  proyectos: [],
  actividad: [],
};

let serverSupabase: http.Server;

function escuchar(server: http.Server, port: number): Promise<void> {
  return new Promise((resolve) => server.listen(port, resolve));
}

function cerrar(server: http.Server): Promise<void> {
  return new Promise((resolve, reject) => {
    server.close((error) => (error ? reject(error) : resolve()));
  });
}

function cookieDeSesion(): string {
  const sesion = {
    access_token: "token-falso-de-prueba-sin-secreto",
    refresh_token: "r",
    token_type: "bearer",
    expires_in: 3600,
    expires_at: Math.floor(Date.now() / 1000) + 3600,
    user: {
      id: "usr-mock-1234",
      aud: "authenticated",
      role: "authenticated",
      email: "prueba@sentinels.test",
    },
  };
  return `base64-${Buffer.from(JSON.stringify(sesion)).toString("base64url")}`;
}

async function iniciarSesion(page: Page): Promise<void> {
  await page.context().addCookies([
    {
      name: "sb-localhost-auth-token",
      value: cookieDeSesion(),
      domain: "localhost",
      path: "/",
    },
  ]);
}

async function interceptarApi(
  page: Page,
  manejarIa: (route: Route, pathname: string) => Promise<void>,
): Promise<void> {
  await page.route(`${API_ORIGIN}/**`, async (route) => {
    const url = new URL(route.request().url());
    const { pathname } = url;

    if (pathname === "/inicio") {
      await route.fulfill({ status: 200, json: respuestaInicio });
      return;
    }
    if (pathname === "/cuota") {
      await route.fulfill({
        status: 200,
        json: { usadas: 0, limite: 20, restantes: 20 },
      });
      return;
    }
    if (pathname === "/health") {
      await route.fulfill({ status: 200, json: { estado: "disponible" } });
      return;
    }
    if (pathname === "/proyectos") {
      await route.fulfill({
        status: 200,
        json: [{ id: PROYECTO_ID, nombre: "Proyecto de prueba" }],
      });
      return;
    }
    if (pathname === `/proyectos/${PROYECTO_ID}/analisis/ultimo`) {
      await route.fulfill({ status: 200, json: analisis });
      return;
    }
    if (
      pathname.startsWith(`/proyectos/${PROYECTO_ID}/hallazgos/`) ||
      pathname === `/proyectos/${PROYECTO_ID}/analisis/${ANALISIS_ID}/resumen`
    ) {
      await manejarIa(route, pathname);
      return;
    }

    await route.fulfill({ status: 200, json: {} });
  });
}

async function abrirAnalisis(page: Page): Promise<void> {
  await iniciarSesion(page);
  await interceptarApi(page, async (route) => {
    await route.fulfill({ status: 503, json: {} });
  });
  await page.goto(`/proyectos/${PROYECTO_ID}/analisis#hallazgo-${HALLAZGO_ID}`);
  await expect(page.getByText("Detalle del hallazgo", { exact: true })).toBeVisible();
}

test.beforeAll(async () => {
  serverSupabase = http.createServer((request, response) => {
    response.setHeader("Access-Control-Allow-Origin", "*");
    response.setHeader("Access-Control-Allow-Headers", "*");
    response.setHeader("Access-Control-Allow-Methods", "*");
    response.setHeader("Content-Type", "application/json");

    if (request.url?.includes("/auth/v1/user") || request.url?.includes("/auth/v1/token")) {
      response.writeHead(200);
      response.end(
        JSON.stringify({
          id: "usr-mock-1234",
          aud: "authenticated",
          role: "authenticated",
          email: "prueba@sentinels.test",
          user_metadata: { name: "Usuario de Prueba" },
          created_at: new Date().toISOString(),
        }),
      );
      return;
    }

    response.writeHead(200);
    response.end("{}");
  });
  await escuchar(serverSupabase, 54321);
});

test.afterAll(async () => {
  await cerrar(serverSupabase);
});

test.describe("Servidor dormido (SP8-A16.2)", () => {
  test("muestra el aviso tras cinco segundos y lo quita cuando responde la API", async ({
    page,
  }) => {
    // PA-029.7 nombra una brecha del motor en los insumos; se sigue SP7-A21 y se verifica Inicio,
    // donde el diseño y la implementación muestran el aviso de despertar del servidor.
    await page.clock.install();
    await iniciarSesion(page);

    let liberarRespuesta!: () => void;
    const respuestaPendiente = new Promise<void>((resolve) => {
      liberarRespuesta = resolve;
    });
    let indicarPeticion!: () => void;
    const peticionRecibida = new Promise<void>((resolve) => {
      indicarPeticion = resolve;
    });

    await page.route(`${API_ORIGIN}/**`, async (route) => {
      const { pathname } = new URL(route.request().url());
      if (pathname === "/inicio") {
        indicarPeticion();
        await respuestaPendiente;
        await route.fulfill({ status: 200, json: respuestaInicio });
        return;
      }
      if (pathname === "/cuota" || pathname === "/health") {
        await route.fulfill({ status: 200, json: {} });
        return;
      }
      await route.fulfill({ status: 200, json: {} });
    });

    await page.goto("/inicio", { waitUntil: "domcontentloaded" });
    await peticionRecibida;
    await page.clock.fastForward(5_000);

    const aviso = page.getByText(TEXTO_DESPERTANDO, { exact: true });
    await expect(aviso).toBeVisible();
    liberarRespuesta();
    await expect(aviso).toBeHidden();
    await expect(page.getByRole("heading", { name: "Inicio" })).toBeVisible();
  });
});

test.describe("Doble clic en consultas de IA (SP8-A16.2)", () => {
  test("explicación: dos clics al botón principal generan una sola llamada", async ({ page }) => {
    let llamadas = 0;
    let liberarRespuesta!: () => void;
    const respuestaPendiente = new Promise<void>((resolve) => {
      liberarRespuesta = resolve;
    });

    await iniciarSesion(page);
    await interceptarApi(page, async (route, pathname) => {
      if (pathname.endsWith("/explicacion")) {
        llamadas += 1;
        await respuestaPendiente;
        await route.fulfill({ status: 503, json: {} });
        return;
      }
      await route.fulfill({ status: 503, json: {} });
    });
    await page.goto(`/proyectos/${PROYECTO_ID}/analisis#hallazgo-${HALLAZGO_ID}`);
    const boton = page.getByRole("button", { name: "Explicar con IA", exact: true });
    await expect(boton).toBeVisible();
    await boton.scrollIntoViewIfNeeded();
    const caja = await boton.boundingBox();
    if (!caja) throw new Error("No se encontró el botón para explicar.");
    await page.mouse.dblclick(caja.x + caja.width / 2, caja.y + caja.height / 2);
    await expect.poll(() => llamadas).toBe(1);
    liberarRespuesta();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();
    expect(llamadas).toBe(1);
  });

  test("alternativas: dos clics al botón principal generan una sola llamada", async ({ page }) => {
    let llamadas = 0;
    let liberarRespuesta!: () => void;
    const respuestaPendiente = new Promise<void>((resolve) => {
      liberarRespuesta = resolve;
    });

    await abrirAnalisis(page);
    await page.route(
      `${API_ORIGIN}/proyectos/${PROYECTO_ID}/hallazgos/${HALLAZGO_ID}/alternativas`,
      async (route) => {
        llamadas += 1;
        await respuestaPendiente;
        await route.fulfill({ status: 503, json: {} });
      },
    );
    const boton = page.getByRole("button", { name: "Proponer alternativas", exact: true });
    await boton.scrollIntoViewIfNeeded();
    const caja = await boton.boundingBox();
    if (!caja) throw new Error("No se encontró el botón para proponer alternativas.");
    await page.mouse.dblclick(caja.x + caja.width / 2, caja.y + caja.height / 2);
    await expect.poll(() => llamadas).toBe(1);
    liberarRespuesta();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();
    expect(llamadas).toBe(1);
  });

  test("resumen: dos clics al botón principal generan una sola llamada", async ({ page }) => {
    let llamadas = 0;
    let liberarRespuesta!: () => void;
    const respuestaPendiente = new Promise<void>((resolve) => {
      liberarRespuesta = resolve;
    });

    await abrirAnalisis(page);
    await page.route(
      `${API_ORIGIN}/proyectos/${PROYECTO_ID}/analisis/${ANALISIS_ID}/resumen`,
      async (route) => {
        llamadas += 1;
        await respuestaPendiente;
        await route.fulfill({ status: 503, json: {} });
      },
    );
    const boton = page.getByRole("button", { name: "Resumir con IA", exact: true });
    await boton.scrollIntoViewIfNeeded();
    const caja = await boton.boundingBox();
    if (!caja) throw new Error("No se encontró el botón para resumir.");
    await page.mouse.dblclick(caja.x + caja.width / 2, caja.y + caja.height / 2);
    await expect.poll(() => llamadas).toBe(1);
    liberarRespuesta();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();
    expect(llamadas).toBe(1);
  });

  test("reintentar explicación con dos clics genera una sola llamada adicional", async ({ page }) => {
    let llamadas = 0;
    let liberarReintento!: () => void;
    const reintentoPendiente = new Promise<void>((resolve) => {
      liberarReintento = resolve;
    });

    await iniciarSesion(page);
    await interceptarApi(page, async (route, pathname) => {
      if (pathname.endsWith("/explicacion")) {
        llamadas += 1;
        if (llamadas === 2) await reintentoPendiente;
      }
      await route.fulfill({ status: 503, json: {} });
    });
    await page.goto(`/proyectos/${PROYECTO_ID}/analisis#hallazgo-${HALLAZGO_ID}`);
    await page.getByRole("button", { name: "Explicar con IA", exact: true }).click();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();

    const reintentar = page.getByRole("button", { name: "Reintentar", exact: true });
    await reintentar.scrollIntoViewIfNeeded();
    const caja = await reintentar.boundingBox();
    if (!caja) throw new Error("No se encontró el botón Reintentar de explicación.");
    await page.mouse.dblclick(caja.x + caja.width / 2, caja.y + caja.height / 2);
    await expect.poll(() => llamadas).toBe(2);
    liberarReintento();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();
    expect(llamadas).toBe(2);
  });

  test("reintentar alternativas con dos clics genera una sola llamada adicional", async ({ page }) => {
    let llamadas = 0;
    let liberarReintento!: () => void;
    const reintentoPendiente = new Promise<void>((resolve) => {
      liberarReintento = resolve;
    });

    await abrirAnalisis(page);
    await page.route(
      `${API_ORIGIN}/proyectos/${PROYECTO_ID}/hallazgos/${HALLAZGO_ID}/alternativas`,
      async (route) => {
        llamadas += 1;
        if (llamadas === 2) await reintentoPendiente;
        await route.fulfill({ status: 503, json: {} });
      },
    );
    await page.getByRole("button", { name: "Proponer alternativas", exact: true }).click();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();

    const reintentar = page.getByRole("button", { name: "Reintentar", exact: true });
    await reintentar.scrollIntoViewIfNeeded();
    const caja = await reintentar.boundingBox();
    if (!caja) throw new Error("No se encontró el botón Reintentar de alternativas.");
    await page.mouse.dblclick(caja.x + caja.width / 2, caja.y + caja.height / 2);
    await expect.poll(() => llamadas).toBe(2);
    liberarReintento();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();
    expect(llamadas).toBe(2);
  });

  test("reintentar resumen con dos clics genera una sola llamada adicional", async ({ page }) => {
    let llamadas = 0;
    let liberarReintento!: () => void;
    const reintentoPendiente = new Promise<void>((resolve) => {
      liberarReintento = resolve;
    });

    await abrirAnalisis(page);
    await page.route(
      `${API_ORIGIN}/proyectos/${PROYECTO_ID}/analisis/${ANALISIS_ID}/resumen`,
      async (route) => {
        llamadas += 1;
        if (llamadas === 2) await reintentoPendiente;
        await route.fulfill({ status: 503, json: {} });
      },
    );
    await page.getByRole("button", { name: "Resumir con IA", exact: true }).click();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();

    const reintentar = page.getByRole("button", { name: "Reintentar", exact: true });
    await reintentar.scrollIntoViewIfNeeded();
    const caja = await reintentar.boundingBox();
    if (!caja) throw new Error("No se encontró el botón Reintentar de resumen.");
    await page.mouse.dblclick(caja.x + caja.width / 2, caja.y + caja.height / 2);
    await expect.poll(() => llamadas).toBe(2);
    liberarReintento();
    await expect(page.getByText(TEXTO_503, { exact: true })).toBeVisible();
    expect(llamadas).toBe(2);
  });
});
