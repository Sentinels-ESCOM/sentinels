import { expect, test, type Page, type Route } from "@playwright/test";
import {
  ANALISIS_ESTADOS,
  API_ORIGIN,
  iniciarSesion,
  PROYECTO_ID,
} from "./playwright-helpers";
import { crearServidorSupabase } from "./mock-servers";

// SP8-A18.2: subir y analizar con la API simulada lenta (se ve la etapa en curso) y con error
// (el texto sale del `codigo`, la etapa donde se cortó se queda y «Reintentar» repite lo mismo).
// SP8-A19.1: los botones dicen «Analizar código» y siguen a la vista, deshabilitados, mientras esperan.

const ARCHIVOS = [
  { ruta: "ventas.py", lineas: 40, analizable: true },
  { ruta: "caja.py", lineas: 22, analizable: true },
  { ruta: "notas.txt", lineas: 3, analizable: false },
];

type Manejador = (route: Route) => Promise<void>;

/** API simulada: `especial` decide la ruta bajo prueba; el resto responde de inmediato. */
async function simularApi(page: Page, ruta: string, especial: Manejador) {
  await page.route(`${API_ORIGIN}/**`, async (route) => {
    const { pathname } = new URL(route.request().url());
    const metodo = route.request().method();
    if (pathname === ruta && metodo === "POST") return especial(route);
    if (pathname === "/cuota") {
      return route.fulfill({ status: 200, json: { usadas: 0, limite: 20, restantes: 20 } });
    }
    if (pathname === "/proyectos") {
      return route.fulfill({ status: 200, json: [{ id: PROYECTO_ID, nombre: "Proyecto de prueba" }] });
    }
    if (pathname === `/proyectos/${PROYECTO_ID}/archivos`) {
      return route.fulfill({ status: 200, json: { archivos: ARCHIVOS } });
    }
    if (pathname === `/proyectos/${PROYECTO_ID}/analisis/ultimo`) {
      return route.fulfill({ status: 200, json: ANALISIS_ESTADOS });
    }
    return route.fulfill({ status: 200, json: {} });
  });
}

function pendiente() {
  let soltar!: () => void;
  const promesa = new Promise<void>((resolve) => (soltar = resolve));
  return { promesa, soltar };
}

/** La etapa activa del indicador (aria-current="step"). */
// Con page.route el navegador no termina de enviar el cuerpo mientras la prueba lo detiene, así que
// el paso a «Revisando el archivo» (upload.onload) no ocurre aquí; lo cubre src/lib/subida.test.ts.
const ETAPA_DE_SUBIDA = /^(Subiendo|Revisando el archivo)$/;
const etapaActiva = (page: Page) => page.locator('[aria-current="step"]');

async function pegarCodigo(page: Page) {
  await page.goto(`/proyectos/${PROYECTO_ID}`);
  await page.getByRole("button", { name: "Pegar código (RF-05)" }).click();
  await page.getByLabel("Código Python").fill("def total(xs):\n    return sum(xs)\n");
}

const servidorSupabase = crearServidorSupabase();

test.beforeAll(async () => {
  await new Promise<void>((resolve) => servidorSupabase.listen(54321, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve, reject) => {
    servidorSupabase.close((error) => (error ? reject(error) : resolve()));
  });
});

test.describe("Subir código (SP8-A18)", () => {
  test("API lenta: se ve la etapa en curso y el botón sigue a la vista, deshabilitado", async ({ page }) => {
    await iniciarSesion(page);
    const respuesta = pendiente();
    await simularApi(page, `/proyectos/${PROYECTO_ID}/pegado`, async (route) => {
      await respuesta.promesa;
      await route.fulfill({ status: 201, json: { archivos: [ARCHIVOS[0]] } });
    });
    await pegarCodigo(page);

    const boton = page.getByRole("button", { name: /Guardar código|Guardando código/ });
    await boton.click();
    await expect(etapaActiva(page)).toHaveText(ETAPA_DE_SUBIDA);
    await expect(page.getByText(/^Etapa [12] de 4 · puede tardar unos segundos$/)).toBeVisible();
    await expect(boton).toBeVisible();
    await expect(boton).toBeDisabled();

    respuesta.soltar();
    await expect(page.getByText("✔ Código guardado correctamente")).toBeVisible();
    await expect(page.getByRole("link", { name: "Analizar código" })).toHaveAttribute(
      "href",
      `/proyectos/${PROYECTO_ID}/analisis`,
    );
    await expect(etapaActiva(page)).toHaveCount(0);
  });

  test("error con código: el texto del diseño, la etapa se queda y «Reintentar» manda lo mismo", async ({
    page,
  }) => {
    await iniciarSesion(page);
    const cuerpos: string[] = [];
    await simularApi(page, `/proyectos/${PROYECTO_ID}/pegado`, async (route) => {
      cuerpos.push(route.request().postData() ?? "");
      if (cuerpos.length === 1) {
        await route.fulfill({
          status: 504,
          json: { codigo: "tiempo_agotado", mensaje: "texto crudo que no debe salir" },
        });
        return;
      }
      await route.fulfill({ status: 201, json: { archivos: [ARCHIVOS[0]] } });
    });
    await pegarCodigo(page);
    await page.getByRole("button", { name: "Guardar código pegado" }).click();

    await expect(
      page.getByText(
        "Tardó más de lo permitido y se detuvo. Prueba con un archivo más pequeño o inténtalo de nuevo.",
      ),
    ).toBeVisible();
    await expect(page.getByText("texto crudo que no debe salir")).toHaveCount(0);
    await expect(etapaActiva(page)).toHaveText(ETAPA_DE_SUBIDA);

    await page.getByRole("button", { name: "Reintentar" }).click();
    await expect(page.getByText("✔ Código guardado correctamente")).toBeVisible();
    expect(cuerpos).toHaveLength(2);
    expect(cuerpos[1]).toBe(cuerpos[0]);
  });
});

test.describe("Analizar código (SP8-A18 y A19)", () => {
  test("API lenta: «Analizando 2 archivos» con los archivos reales y luego «Listo»", async ({ page }) => {
    await iniciarSesion(page);
    const respuesta = pendiente();
    await simularApi(page, `/proyectos/${PROYECTO_ID}/analisis`, async (route) => {
      await respuesta.promesa;
      await route.fulfill({ status: 201, json: ANALISIS_ESTADOS });
    });
    await page.goto(`/proyectos/${PROYECTO_ID}/analisis`);

    const boton = page.getByRole("button", { name: "Analizar código", exact: true });
    await boton.click();
    await expect(etapaActiva(page)).toHaveText("Analizando 2 archivos");
    await expect(page.getByText("Etapa 3 de 4 · puede tardar unos segundos")).toBeVisible();
    await expect(boton).toBeDisabled();

    respuesta.soltar();
    await expect(page.getByText("Etapa 4 de 4", { exact: true })).toBeVisible();
    await expect(boton).toBeEnabled();
  });

  test("error sin código: «Algo falló de nuestro lado» con Reintentar; la etapa 3 se queda", async ({
    page,
  }) => {
    await iniciarSesion(page);
    let intentos = 0;
    await simularApi(page, `/proyectos/${PROYECTO_ID}/analisis`, async (route) => {
      intentos += 1;
      if (intentos === 1) {
        await route.fulfill({ status: 503, json: {} });
        return;
      }
      await route.fulfill({ status: 201, json: ANALISIS_ESTADOS });
    });
    await page.goto(`/proyectos/${PROYECTO_ID}/analisis`);
    await page.getByRole("button", { name: "Analizar código", exact: true }).click();

    await expect(
      page.getByText(
        "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.",
      ),
    ).toBeVisible();
    await expect(etapaActiva(page)).toHaveText("Analizando 2 archivos");

    await page.getByRole("button", { name: "Reintentar" }).click();
    await expect(page.getByText("Etapa 4 de 4", { exact: true })).toBeVisible();
    expect(intentos).toBe(2);
  });
});
