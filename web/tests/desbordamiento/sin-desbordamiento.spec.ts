import http from "node:http";
import { test, expect } from "@playwright/test";
import { tresAlternativasLargas } from "../../src/lib/__fixtures__/alternativas";
import { crearMocksLocales } from "./mock-servers";
import {
  agregarCookieSesion,
  API_ORIGIN,
  HALLAZGO_ID,
  iniciarSesion,
  interceptarApi,
  medirDesbordamientoHorizontal,
  PROYECTO_ID,
  esperarTextoSinRecorte,
} from "./playwright-helpers";
import { TEXTO_ACEPTACION_POR_PROYECTO } from "../../src/lib/explicaciones";
import { EVENTO_CUOTA_IA } from "../../src/lib/cuota-ia";
import { TEXTO_DESPERTANDO } from "../../src/lib/servidor-dormido";

// SP8-A15: las alternativas largas traen también `tiempos` (contrato v0.8) con cifras grandes y un
// motivo largo, para que la tarjeta y la columna «Tiempo» entren en la prueba de desbordamiento.
const TIEMPOS_LARGOS = [
  { estado: "medido", original_ms: 123456.7, optimizada_ms: 98765.4, mejora_pct: 20, corridas: 15, motivo: null },
  { estado: "medido", original_ms: 98765.4, optimizada_ms: 123456.7, mejora_pct: -25, corridas: 15, motivo: null },
  {
    estado: "no medido",
    original_ms: null,
    optimizada_ms: null,
    mejora_pct: null,
    corridas: null,
    motivo:
      "El entorno aislado no está disponible en el servidor y por eso no se pudo correr la función original ni la optimizada con la misma entrada fija.",
  },
];
const ALTERNATIVAS_LARGAS_CON_TIEMPOS = {
  ...tresAlternativasLargas,
  alternativas: tresAlternativasLargas.alternativas.map((alternativa, i) => ({ ...alternativa, tiempos: TIEMPOS_LARGOS[i] })),
};

const ANCHOS = [390, 768, 1366, 1600] as const;

const RUTAS = [
  "/",
  "/entrar",
  "/registro",
  "/ajustes",
  "/diseno",
  "/inicio",
  "/proyectos",
  "/proyectos/mock-proj-1234",
  "/proyectos/mock-proj-1234/contexto",
  "/proyectos/mock-proj-1234/analisis",
  "/proyectos/mock-proj-1234/reglas"
];

// Rutas que exigen sesión: si la cookie simulada no es válida, el middleware manda a /entrar y la
// prueba mediría la pantalla de inicio de sesión (verde gratis, hallazgo H5 de la S025).
const PUBLICAS = new Set(["/", "/entrar", "/registro", "/diseno"]);

const ANALISIS_ALTERNATIVAS = {
  analisis_id: "aid-alternativas-largas",
  total: 1,
  por_severidad: { crítica: 0, alta: 0, media: 1, baja: 0 },
  por_regla: { "ruff E501": 1 },
  reglas_evaluadas: ["ruff E501"],
  version_motor: "0.1.0",
  creado_en: "2026-11-07T12:00:00.000Z",
  hallazgos: [
    {
      id: "hallazgo-alternativas-largas",
      archivo: "api/tests/corpus/ejemplo.py",
      linea: 3,
      regla: "ruff E501",
      rf: "RF-09",
      severidad: "media",
      mensaje: "La línea supera la longitud recomendada.",
      instrumento: { nombre: "ruff", version: "0.15.1" },
      estado: "detectado por regla",
      version_motor: "0.1.0",
    },
  ],
};

let serverSupabase: http.Server;
let serverApi: http.Server;

test.beforeAll(async () => {
  const mocks = crearMocksLocales();
  serverSupabase = mocks.serverSupabase;
  serverApi = mocks.serverApi;

  await new Promise<void>((resolve) => serverSupabase.listen(54321, resolve));
  await new Promise<void>((resolve) => serverApi.listen(8000, resolve));
});

test.afterAll(async () => {
  await new Promise<void>((resolve) => serverSupabase.close(() => resolve()));
  await new Promise<void>((resolve) => serverApi.close(() => resolve()));
});

test.describe("Prueba automática: ninguna pantalla se sale de la ventana (SP6-A11)", () => {
  for (const ruta of RUTAS) {
    for (const ancho of ANCHOS) {
      test(`Ruta ${ruta} a ${ancho}px no debe tener desbordamiento horizontal`, async ({ page, context }) => {
        await page.setViewportSize({ width: ancho, height: 900 });

        // Inyectar cookie de sesión simulada para rutas protegidas
        await agregarCookieSesion(context);

        await page.goto(`http://localhost:3000${ruta}`, { waitUntil: "networkidle" });

        if (!PUBLICAS.has(ruta)) {
          expect(new URL(page.url()).pathname, `${ruta} redirigió: la sesión simulada no entró`).toBe(ruta);
        }

        // Medir ancho de desplazamiento vs ancho de cliente
        const medidas = await page.evaluate(() => ({
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth
        }));

        expect(
          medidas.scrollWidth,
          `Desbordamiento detectado en ${ruta} a ${ancho}px: scrollWidth (${medidas.scrollWidth}px) > clientWidth (${medidas.clientWidth}px)`
        ).toBeLessThanOrEqual(medidas.clientWidth);
      });
    }
  }

  for (const ancho of [390, 1366] as const) {
    test(`Alternativas largas a ${ancho}px no desbordan el documento`, async ({ page, context }) => {
      await page.setViewportSize({ width: ancho, height: 900 });

      await agregarCookieSesion(context);

      await page.route(
        "http://localhost:8000/proyectos/mock-proj-1234/analisis/ultimo",
        async (route) => {
          await route.fulfill({
            status: 200,
            contentType: "application/json",
            body: JSON.stringify(ANALISIS_ALTERNATIVAS),
          });
        },
      );

      await page.route(
        /^http:\/\/localhost:8000\/proyectos\/mock-proj-1234\/hallazgos\/[^/]+\/alternativas$/,
        async (route) => {
          if (route.request().method() !== "POST") {
            await route.continue();
            return;
          }
          await route.fulfill({
            status: 200,
            contentType: "application/json",
            body: JSON.stringify(ALTERNATIVAS_LARGAS_CON_TIEMPOS),
          });
        },
      );

      await page.goto("/proyectos/mock-proj-1234/analisis", { waitUntil: "domcontentloaded" });
      const hallazgo = page.getByRole("region", { name: "Hallazgos" }).getByRole("button").first();
      await expect(hallazgo).toBeVisible();
      await hallazgo.click();
      await expect(page.getByText("Detalle del hallazgo", { exact: true })).toBeVisible();

      await page.getByRole("button", { name: "Proponer alternativas", exact: true }).click();
      const dialogo = page.getByRole("dialog");
      await expect(dialogo.getByRole("heading", { name: "Correcciones propuestas" })).toBeVisible();
      await expect(dialogo.getByText("La IA propuso 3 alternativas")).toBeVisible();
      await expect(dialogo.getByRole("region", { name: "Tiempos antes y después" }).first()).toBeVisible();

      const medidas = await page.evaluate(() => ({
        documento: {
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth,
        },
        cuerpo: {
          scrollWidth: document.body.scrollWidth,
          clientWidth: document.body.clientWidth,
        },
      }));

      expect(
        medidas.documento.scrollWidth,
        `Desbordamiento de document en alternativas a ${ancho}px: scrollWidth (${medidas.documento.scrollWidth}px) > clientWidth (${medidas.documento.clientWidth}px)`,
      ).toBeLessThanOrEqual(medidas.documento.clientWidth);
      expect(
        medidas.cuerpo.scrollWidth,
        `Desbordamiento de body en alternativas a ${ancho}px: scrollWidth (${medidas.cuerpo.scrollWidth}px) > clientWidth (${medidas.cuerpo.clientWidth}px)`,
      ).toBeLessThanOrEqual(medidas.cuerpo.clientWidth);

      const idsAlternativas = ["alt-larga-1", "alt-larga-2", "alt-larga-3"] as const;
      const pestañas = idsAlternativas.map((id) =>
        dialogo.getByRole("tab", { name: new RegExp(`^${id}`) }),
      );

      if (ancho === 390) {
        const tarjetas = dialogo.locator('[class~="sm:hidden"]');
        await expect(tarjetas).toBeVisible();
        await expect(dialogo.locator("table")).toBeHidden();
        const botonesTarjeta = tarjetas.getByRole("button");
        await expect(botonesTarjeta).toHaveCount(idsAlternativas.length);
        for (let indice = 0; indice < idsAlternativas.length; indice += 1) {
          await expect(botonesTarjeta.nth(indice)).toBeVisible();
        }
      } else {
        const contenedorTabla = dialogo.locator("table").locator("..");
        await expect(contenedorTabla).toBeVisible();
        await expect(contenedorTabla).toHaveCSS("overflow-x", "auto");
      }

      for (let indice = 0; indice < idsAlternativas.length; indice += 1) {
        const pestaña = pestañas[indice];
        if (ancho === 390) {
          await dialogo.locator('[class~="sm:hidden"]').getByRole("button").nth(indice).click();
        } else {
          await pestaña.click();
        }
        await expect(pestaña).toHaveAttribute("aria-selected", "true");

        const bloqueDiff = dialogo.locator('pre[aria-label^="Diff de "]');
        await expect(bloqueDiff).toHaveCount(1);
        await expect(bloqueDiff).toBeVisible();
        await expect(bloqueDiff).toHaveCSS("overflow-x", "auto");

        const medidasAlternativa = await page.evaluate(() => ({
          documento: {
            scrollWidth: document.documentElement.scrollWidth,
            clientWidth: document.documentElement.clientWidth,
          },
          cuerpo: {
            scrollWidth: document.body.scrollWidth,
            clientWidth: document.body.clientWidth,
          },
        }));

        expect(
          medidasAlternativa.documento.scrollWidth,
          `Desbordamiento de document en ${idsAlternativas[indice]} a ${ancho}px: scrollWidth (${medidasAlternativa.documento.scrollWidth}px) > clientWidth (${medidasAlternativa.documento.clientWidth}px)`,
        ).toBeLessThanOrEqual(medidasAlternativa.documento.clientWidth);
        expect(
          medidasAlternativa.cuerpo.scrollWidth,
          `Desbordamiento de body en ${idsAlternativas[indice]} a ${ancho}px: scrollWidth (${medidasAlternativa.cuerpo.scrollWidth}px) > clientWidth (${medidasAlternativa.cuerpo.clientWidth}px)`,
        ).toBeLessThanOrEqual(medidasAlternativa.cuerpo.clientWidth);
      }
    });
  }

});

const MOTIVO_ENTRADA_INVALIDA =
      "La ruta del archivo es demasiado larga para aceptarse en este análisis.";

    const ESTADOS_DE_ERROR = [
      {
        codigo: "sin_respuesta",
        nombre: "API sin respuesta",
        status: null,
        textos: [
          "No se pudo conectar con la API. Verifica que esté disponible e inténtalo de nuevo.",
        ],
        accion: "Reintentar",
      },
      {
        codigo: "sin_sesion",
        nombre: "sesión terminada",
        status: 401,
        textos: ["Tu sesión terminó. Inicia sesión de nuevo para continuar."],
        accion: "Iniciar sesión",
      },
      {
        codigo: "sin_permiso",
        nombre: "sin permiso",
        status: 403,
        textos: ["No tienes permiso para ver esto. Pídele acceso a quien lo compartió."],
      },
      {
        codigo: "no_encontrado",
        nombre: "no encontrado",
        status: 404,
        textos: ["Esto ya no existe; puede que se haya borrado."],
        accion: "Volver a Proyectos",
      },
      {
        codigo: "entrada_invalida",
        nombre: "entrada inválida",
        status: 422,
        textos: ["Lo que enviaste no se puede analizar:", MOTIVO_ENTRADA_INVALIDA],
      },
      {
        codigo: "sin_aceptacion",
        nombre: "falta aceptar el envío a IA",
        status: 403,
        textos: [
          "Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.",
          TEXTO_ACEPTACION_POR_PROYECTO,
        ],
        accion: "Revisar y aceptar",
      },
      {
        codigo: "sin_cuota",
        nombre: "cuota agotada",
        status: 429,
        textos: [
          "Usaste las 20 consultas de IA de hoy. Mañana vuelves a tener 20. Lo que detectó el motor sigue disponible.",
        ],
      },
      {
        codigo: "ia_no_responde",
        nombre: "proveedor de IA no responde",
        status: 503,
        textos: [
          "El proveedor del modelo no contestó. Inténtalo de nuevo en unos minutos; lo que detectó el motor sigue disponible.",
        ],
        accion: "Reintentar",
      },
      {
        codigo: "entorno_no_disponible",
        nombre: "entorno aislado no disponible",
        status: 503,
        textos: [
          "Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí.",
        ],
      },
      {
        codigo: "tiempo_agotado",
        nombre: "tiempo agotado",
        status: 504,
        textos: [
          "Tardó más de lo permitido y se detuvo. Prueba con un archivo más pequeño o inténtalo de nuevo.",
        ],
        accion: "Reintentar",
      },
      {
        codigo: "error_interno",
        nombre: "error interno",
        status: 500,
        textos: [
          "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.",
        ],
        accion: "Reintentar",
      },
    ] as const;

    const ANCHOS_ESTADOS = [390, 1366] as const;
    const OPERACIONES_IA = [
      { nombre: "explicación", ruta: "explicacion" },
      { nombre: "alternativas", ruta: "alternativas" },
      { nombre: "resumen", ruta: "resumen" },
    ] as const;
    // S042-P3 (b): el límite y las restantes salen de GET /cuota (aquí la API simulada responde
    // limite 20 y restantes 20); antes el 20 estaba escrito a mano en la web.
    const TEXTO_CONSUMO_CUOTA = "Usa 1 de las 20 consultas de IA del día · te quedan 20.";

    test.describe("Estados largos del diseño (SP8-A16.3)", () => {
      for (const ancho of ANCHOS_ESTADOS) {
        test(`Inicio a ${ancho}px muestra despertar, cuota y entorno aislado sin recortes`, async ({
          page,
        }) => {
          await page.setViewportSize({ width: ancho, height: 900 });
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

          await page.route(`${API_ORIGIN}/inicio`, async (route) => {
            indicarPeticion();
            await respuestaPendiente;
            await route.fulfill({
              status: 200,
              json: {
                total_proyectos: 0,
                ultimo_analisis_en: null,
                hallazgos: { crítica: 0, alta: 0, media: 0, baja: 0 },
                proyectos: [],
                actividad: [],
              },
            });
          });
          await page.route(`${API_ORIGIN}/health`, async (route) => {
            await route.fulfill({
              status: 200,
              json: {
                motor: "0.1.0",
                ia: { proveedor: "gemini", modelo: "gemini-flash" },
                entorno_aislado: false,
              },
            });
          });
          await page.route(`${API_ORIGIN}/cuota`, async (route) => {
            await route.fulfill({
              status: 200,
              json: { usadas: 0, limite: 20, restantes: 20 },
            });
          });

          await page.goto("/inicio", { waitUntil: "domcontentloaded" });
          await peticionRecibida;
          await page.clock.fastForward(5_000);

          await expect(page.getByText(TEXTO_DESPERTANDO, { exact: true })).toBeVisible();
          await esperarTextoSinRecorte(page, TEXTO_DESPERTANDO);
          liberarRespuesta();
          await expect(page.getByText(TEXTO_DESPERTANDO, { exact: true })).toBeHidden();
          await expect(page.getByText("20", { exact: true })).toBeVisible();
          await expect(page.getByText("de 20 disponibles", { exact: true })).toBeVisible();
          await expect(
            page.getByText("Se reinician a las 00:00. Una consulta que falla no se cuenta.", {
              exact: true,
            }),
          ).toBeVisible();
          await expect(page.getByText("Entorno aislado inactivo.", { exact: true })).toBeVisible();
          await expect(
            page.getByText(
              "Las correcciones se proponen y se revisan; la ejecución aislada no está activa en esta versión (ADR-0003).",
              { exact: true },
            ),
          ).toBeVisible();

          for (const texto of [
            "Se reinician a las 00:00. Una consulta que falla no se cuenta.",
            "Entorno aislado inactivo.",
            "Las correcciones se proponen y se revisan; la ejecución aislada no está activa en esta versión (ADR-0003).",
          ]) {
            await esperarTextoSinRecorte(page, texto);
          }

          const medidas = await medirDesbordamientoHorizontal(page);
          expect(medidas.documento.scrollWidth).toBeLessThanOrEqual(medidas.documento.clientWidth);
          expect(medidas.cuerpo.scrollWidth).toBeLessThanOrEqual(medidas.cuerpo.clientWidth);
        });

        for (const operacion of OPERACIONES_IA) {
          for (const estado of ESTADOS_DE_ERROR) {
            test(`${operacion.nombre}: ${estado.nombre} a ${ancho}px no desborda ni corta texto`, async ({
              page,
            }) => {
              await page.setViewportSize({ width: ancho, height: 900 });
              await iniciarSesion(page);
              await interceptarApi(page, async (route) => {
                if (estado.status === null) {
                  await route.abort("failed");
                  return;
                }
                await route.fulfill({
                  status: estado.status,
                  json: {
                    codigo: estado.codigo,
                    ...(estado.codigo === "entrada_invalida"
                      ? { detail: MOTIVO_ENTRADA_INVALIDA }
                      : {}),
                  },
                });
              });

              const hash = operacion.nombre === "resumen" ? "" : `#hallazgo-${HALLAZGO_ID}`;
              await page.goto(`/proyectos/${PROYECTO_ID}/analisis${hash}`);

              if (operacion.nombre === "explicación") {
                await page.getByRole("button", { name: "Explicar con IA", exact: true }).click();
              } else if (operacion.nombre === "alternativas") {
                await page
                  .getByRole("button", { name: "Proponer alternativas", exact: true })
                  .click();
              } else {
                await page.getByRole("button", { name: "Generar resumen", exact: true }).click();
              }

              // S042-P3 (c, T02.5): un 401 `sin_sesion` ya no deja un aviso dentro de la pantalla;
              // la web va a /entrar y ahí dice por qué.
              if (estado.codigo === "sin_sesion") {
                await page.waitForURL(/\/entrar\?motivo=sesion-vencida$/);
                const aviso = "Tu sesión venció; inicia sesión de nuevo.";
                await expect(page.getByText(aviso, { exact: true })).toBeVisible();
                await esperarTextoSinRecorte(page, aviso);
                const enEntrar = await medirDesbordamientoHorizontal(page);
                expect(enEntrar.documento.scrollWidth).toBeLessThanOrEqual(
                  enEntrar.documento.clientWidth,
                );
                return;
              }

              for (const texto of estado.textos) {
                const mensaje = page.getByText(texto, { exact: true });
                await expect(mensaje).toBeVisible();
                await esperarTextoSinRecorte(page, texto);
              }

              if (estado.accion) {
                const accion =
                  estado.accion === "Reintentar"
                    ? page.getByRole("button", { name: estado.accion, exact: true })
                    : page.getByRole("link", { name: estado.accion, exact: true });
                await expect(accion).toBeVisible();
                await esperarTextoSinRecorte(page, estado.accion);
              }

              await expect(
                page.getByText(TEXTO_CONSUMO_CUOTA, { exact: true }).filter({ visible: true }).first(),
              ).toBeVisible();
              await esperarTextoSinRecorte(page, TEXTO_CONSUMO_CUOTA);

              const medidas = await medirDesbordamientoHorizontal(page);
              expect(
                medidas.documento.scrollWidth,
                `${operacion.nombre}, ${estado.codigo}, ${ancho}px: desborda el documento`,
              ).toBeLessThanOrEqual(medidas.documento.clientWidth);
              expect(
                medidas.cuerpo.scrollWidth,
                `${operacion.nombre}, ${estado.codigo}, ${ancho}px: desborda el body`,
              ).toBeLessThanOrEqual(medidas.cuerpo.clientWidth);
            });
          }
        }
      }
    });

    test.describe("Galería de estados SP8 en /diseno", () => {
      for (const ancho of [390, 1366] as const) {
        test(`los mensajes largos caben a ${ancho}px`, async ({ page }) => {
          await page.setViewportSize({ width: ancho, height: 900 });
          await page.clock.install();
          let llamadasApi = 0;
          await page.route(`${API_ORIGIN}/**`, async (route) => {
            llamadasApi += 1;
            await route.abort();
          });
          await page.goto("/diseno", { waitUntil: "domcontentloaded" });
          await page.evaluate((eventoCuota) => {
            document.documentElement.dataset.cuotaNotificada = "false";
            window.addEventListener(eventoCuota, () => {
              document.documentElement.dataset.cuotaNotificada = "true";
            });
          }, EVENTO_CUOTA_IA);

          const anclas = [
            "estado-cargando",
            "estado-procesando-subiendo",
            "estado-procesando-revisando",
            "estado-procesando-analizando",
            "estado-procesando-listo",
            "estado-consultando-ia",
            "estado-intentando-conectar",
            "estado-sin-respuesta",
            "estado-servidor-despertando",
            "estado-entorno-no-disponible",
            ...ESTADOS_DE_ERROR.filter(({ codigo }) => codigo !== "sin_respuesta").map(
              ({ codigo }) => `estado-${codigo}`,
            ),
          ];
          for (const ancla of anclas) {
            await expect(page.locator(`#${ancla}`)).toHaveCount(1);
          }

          const textos = [
            [
              "#estado-sin_aceptacion",
              "Para usar la IA en este proyecto, primero revisa qué se envía al proveedor y acéptalo. Sin eso, el tablero muestra solo lo que detectó el motor.",
            ],
            [
              "#estado-sin_aceptacion",
              TEXTO_ACEPTACION_POR_PROYECTO,
            ],
            [
              "#estado-sin_cuota",
              // S042-P3 (b): la galería no tiene sesión ni cuota leída, así que el aviso va sin número
              "Usaste todas tus consultas de IA de hoy. Mañana vuelves a tenerlas. Lo que detectó el motor sigue disponible.",
            ],
            [
              "#estado-error_interno",
              "Algo falló de nuestro lado, no del tuyo. Inténtalo de nuevo; si sigue pasando, avísale al equipo.",
            ],
            [
              "#estado-entorno_no_disponible",
              "Las pruebas no se ejecutaron: el entorno aislado no está disponible. Lo que Sentinels revisó sin ejecutar sigue aquí.",
            ],
          ] as const;

          for (const [ancla, texto] of textos) {
            const estado = page.locator(ancla);
            await expect(estado).toBeVisible();
            await expect(estado.getByText(texto, { exact: true })).toBeVisible();
            await esperarTextoSinRecorte(page, texto);
          }

          await page.clock.fastForward(5_000);
          await expect(page.locator("#estado-servidor-despertando")).toContainText(TEXTO_DESPERTANDO);

          const urlInicial = page.url();
          await page
            .locator("#estado-sin-respuesta")
            .getByRole("button", { name: "Reintentar", exact: true })
            .click();
          await page
            .locator("#estado-ia_no_responde")
            .getByRole("button", { name: "Reintentar", exact: true })
            .click();
          await page
            .locator("#estado-sin_aceptacion")
            .getByRole("button", { name: "Revisar y aceptar", exact: true })
            .click();
          expect(page.url()).toBe(urlInicial);
          expect(llamadasApi).toBe(0);
          await expect(page.locator("html")).toHaveAttribute("data-cuota-notificada", "false");

          const medidas = await medirDesbordamientoHorizontal(page);
          expect(medidas.documento.scrollWidth).toBeLessThanOrEqual(
            medidas.documento.clientWidth,
          );
          expect(medidas.cuerpo.scrollWidth).toBeLessThanOrEqual(medidas.cuerpo.clientWidth);
        });
      }
    });
