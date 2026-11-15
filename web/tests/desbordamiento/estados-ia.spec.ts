import { expect, test, type Page } from "@playwright/test";
import { TEXTO_DESPERTANDO } from "../../src/lib/servidor-dormido";
import {
  ANALISIS_ESTADOS as analisis,
  API_ORIGIN,
  HALLAZGO_ID,
  iniciarSesion,
  interceptarApi,
  PROYECTO_ID,
  RESPUESTA_INICIO_ESTADOS as respuestaInicio,
} from "./playwright-helpers";
import { crearServidorSupabase } from "./mock-servers";

const TEXTO_503 =
  "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.";
const ANALISIS_ID = analisis.analisis_id;

async function abrirAnalisis(page: Page): Promise<void> {
  await iniciarSesion(page);
  await interceptarApi(page, async (route) => {
    await route.fulfill({ status: 503, json: {} });
  });
  await page.goto(`/proyectos/${PROYECTO_ID}/analisis#hallazgo-${HALLAZGO_ID}`);
  await expect(page.getByText("Detalle del hallazgo", { exact: true })).toBeVisible();
}

const serverSupabase = crearServidorSupabase();

test.beforeAll(async () => {
  await new Promise<void>((resolve) => serverSupabase.listen(54321, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve, reject) => {
    serverSupabase.close((error) => (error ? reject(error) : resolve()));
  });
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
    const boton = page.getByRole("button", { name: "Generar resumen", exact: true });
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
    await page.getByRole("button", { name: "Generar resumen", exact: true }).click();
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
