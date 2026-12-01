import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { PanelAdministracion } from "./panel-administracion";
import { enlacesSesion, NavegacionSesion } from "./navegacion-sesion";
import type { ConfiguracionAdmin } from "@/lib/administracion";

const CONFIG: ConfiguracionAdmin = {
  consultas_ia_por_dia: 7,
  reglas_apagadas: ["ruff E501"],
  proveedor: "claude",
  origen: "administrador",
  actualizado_en: "2026-11-21T12:00:00Z",
  reglas_disponibles: ["ruff D100", "ruff E501"],
  proveedores_disponibles: ["gemini", "claude"],
};

const sinAccion = () => undefined;
const guardarOk = async () => ({ ok: true as const });

function pintar(estado: Parameters<typeof PanelAdministracion>[0]["estado"]) {
  return renderToStaticMarkup(
    <PanelAdministracion estado={estado} onReintentar={sinAccion} onGuardar={guardarOk} />,
  );
}

describe("PanelAdministracion (SP9-A04.3)", () => {
  it("mientras carga dice que está cargando (nunca datos de ejemplo)", () => {
    const html = pintar({ tipo: "cargando" });
    expect(html).toContain("Cargando la configuración…");
    expect(html).toContain('role="status"');
    expect(html).not.toContain("Guardar cambios");
  });

  // S042-P3 (l): con la API dormida la pantalla avisa, en vez de quedarse en el esqueleto
  it("si el servidor tarda, avisa que está despertando", () => {
    const html = pintar({ tipo: "cargando", despertando: true });
    expect(html).toContain(
      "El servidor estaba en reposo y está despertando. Puede tardar hasta un minuto; no cierres la página.",
    );
    expect(pintar({ tipo: "cargando" })).not.toContain("está despertando");
  });

  it("a una cuenta que no es administradora le dice «Sin permiso» y no muestra controles", () => {
    const html = pintar({
      tipo: "sin-permiso",
      mensaje: "Solo una cuenta administradora puede ver y cambiar la configuración.",
    });
    expect(html).toContain("Sin permiso");
    expect(html).toContain("Solo una cuenta administradora");
    expect(html).not.toContain("cuota-ia");
  });

  it("con error muestra el mensaje y «Reintentar»", () => {
    const html = pintar({ tipo: "error", mensaje: "No se pudo leer la configuración. Inténtalo de nuevo." });
    expect(html).toContain('role="alert"');
    expect(html).toContain("No se pudo leer la configuración.");
    expect(html).toContain("Reintentar");
  });

  it("lista: los tres controles con los valores guardados", () => {
    const html = pintar({ tipo: "lista", configuracion: CONFIG });
    // Cuota
    expect(html).toMatch(/<input[^>]*id="cuota-ia"[^>]*value="7"/);
    // Reglas: D100 encendida, E501 apagada
    expect(html).toMatch(/<input[^>]*id="regla-ruff-D100"[^>]*checked=""/);
    expect(html).not.toMatch(/<input[^>]*id="regla-ruff-E501"[^>]*checked=""/);
    expect(html).toContain("1 apagada.");
    // Modelo: Claude Haiku elegido
    expect(html).toContain("Google Gemini");
    expect(html).toContain("Claude Haiku");
    expect(html).toMatch(/<input[^>]*id="proveedor-claude"[^>]*checked=""/);
    // Sin cambios todavía: el botón no guarda nada
    expect(html).toContain("No hay cambios por guardar.");
    // Nunca se pide ni se muestra una llave
    expect(html.toLowerCase()).not.toMatch(/api[_ ]?key|llave de/);
  });
});

describe("Enlace «Administración» en la barra", () => {
  it("solo aparece para una cuenta administradora", () => {
    expect(enlacesSesion(false).map((e) => e.href)).toEqual(["/inicio", "/proyectos", "/ajustes"]);
    expect(enlacesSesion(true).map((e) => e.href)).toEqual(["/inicio", "/proyectos", "/ajustes", "/admin"]);
    expect(renderToStaticMarkup(<NavegacionSesion ruta="/inicio" />)).not.toContain('href="/admin"');
    const admin = renderToStaticMarkup(<NavegacionSesion ruta="/admin" administrador />);
    const enlace = admin.match(/<a\b[^>]*>Administración<\/a>/)?.[0] ?? "";
    expect(enlace).toContain('href="/admin"');
    expect(enlace).toContain('aria-current="page"');
  });
});
