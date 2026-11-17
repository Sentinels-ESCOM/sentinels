import type { BrowserContext, Page, Route } from "@playwright/test";

export const API_ORIGIN = "http://localhost:8000";
export const PROYECTO_ID = "mock-proj-1234";
export const ANALISIS_ID = "aid-estados-ia";
export const HALLAZGO_ID = "hallazgo-estados-ia";

export const HALLAZGO_ESTADOS = {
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

export const ANALISIS_ESTADOS = {
  analisis_id: ANALISIS_ID,
  total: 1,
  por_severidad: { critica: 0, alta: 0, media: 1, baja: 0 },
  por_regla: { "ruff E501": 1 },
  reglas_evaluadas: ["ruff E501"],
  version_motor: "0.1.0",
  creado_en: "2026-11-14T20:00:00.000Z",
  hallazgos: [HALLAZGO_ESTADOS],
};

export const RESPUESTA_INICIO_ESTADOS = {
  total_proyectos: 0,
  ultimo_analisis_en: null,
  hallazgos: { crítica: 0, alta: 0, media: 0, baja: 0 },
  proyectos: [],
  actividad: [],
};

export function cookieDeSesion(): string {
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

export async function agregarCookieSesion(context: BrowserContext): Promise<void> {
  await context.addCookies([
    {
      name: "sb-localhost-auth-token",
      value: cookieDeSesion(),
      domain: "localhost",
      path: "/",
    },
  ]);
}

export async function iniciarSesion(page: Page): Promise<void> {
  await agregarCookieSesion(page.context());
}

export async function interceptarApi(
  page: Page,
  manejarIa: (route: Route, pathname: string) => Promise<void>,
): Promise<void> {
  await page.route(`${API_ORIGIN}/**`, async (route) => {
    const { pathname } = new URL(route.request().url());

    if (pathname === "/inicio") {
      await route.fulfill({ status: 200, json: RESPUESTA_INICIO_ESTADOS });
      return;
    }
    if (pathname === "/cuota") {
      await route.fulfill({ status: 200, json: { usadas: 0, limite: 20, restantes: 20 } });
      return;
    }
    if (pathname === "/health") {
      await route.fulfill({
        status: 200,
        json: {
          motor: "0.1.0",
          ia: { proveedor: "gemini", modelo: "gemini-flash" },
          entorno_aislado: true,
        },
      });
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
      await route.fulfill({ status: 200, json: ANALISIS_ESTADOS });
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

export async function medirDesbordamientoHorizontal(page: Page): Promise<{
  documento: { scrollWidth: number; clientWidth: number };
  cuerpo: { scrollWidth: number; clientWidth: number };
}> {
  return page.evaluate(() => ({
    documento: {
      scrollWidth: document.documentElement.scrollWidth,
      clientWidth: document.documentElement.clientWidth,
    },
    cuerpo: {
      scrollWidth: document.body.scrollWidth,
      clientWidth: document.body.clientWidth,
    },
  }));
}

export async function esperarTextoSinRecorte(page: Page, texto: string): Promise<void> {
  const localizador = page.getByText(texto, { exact: true });
  const elementos = await localizador.all();
  if (elementos.length === 0) throw new Error(`No se encontró el texto de estado: ${texto}`);

  for (const elemento of elementos) {
    const medidas = await elemento.evaluate((nodo) => ({
      scrollWidth: nodo.scrollWidth,
      clientWidth: nodo.clientWidth,
      scrollHeight: nodo.scrollHeight,
      clientHeight: nodo.clientHeight,
      rect: nodo.getBoundingClientRect().toJSON(),
      viewportWidth: document.documentElement.clientWidth,
    }));

    if (
      medidas.scrollWidth > medidas.clientWidth + 1 ||
      medidas.scrollHeight > medidas.clientHeight + 1 ||
      medidas.rect.left < 0 ||
      medidas.rect.right > medidas.viewportWidth + 1
    ) {
      throw new Error(`El texto del estado está cortado o desborda: ${texto}`);
    }
  }
}
