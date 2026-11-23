"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Barra } from "@/components/sentinels/barra";
import { CuotaSesion } from "@/components/sentinels/cuota-sesion";
import { Pie } from "@/components/sentinels/pie";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";
import { cerrarSesion } from "@/lib/supabase/cerrar-sesion";
import { esAdministrador } from "@/lib/administracion";

type EstadoSesion =
  | { tipo: "oculto" }
  | { tipo: "autenticado"; correo: string }
  | { tipo: "error" };

// Rutas que nunca llevan la barra de sesión: la portada (tiene la suya, §7), las de cuenta, la
// galería de diseño y los callbacks. Todas las demás la llevan cuando hay sesión: /inicio,
// /proyectos, /ajustes y también una página que no existe (no-encontrado, §8).
const RUTAS_SIN_MARCO = ["/", "/entrar", "/registro", "/recuperar", "/nueva-contrasena", "/diseno"];
const PREFIJOS_SIN_MARCO = ["/auth/", "/github/"];

export function requiereEncabezado(ruta: string): boolean {
  if (RUTAS_SIN_MARCO.includes(ruta)) return false;
  return !PREFIJOS_SIN_MARCO.some((prefijo) => ruta.startsWith(prefijo));
}

/** La sesión del navegador, solo en las rutas que llevan marco. La comparten la barra y el pie. */
function useEstadoSesion(pathname: string): EstadoSesion {
  const [estado, setEstado] = useState<EstadoSesion>({ tipo: "oculto" });

  useEffect(() => {
    if (!requiereEncabezado(pathname)) {
      setEstado({ tipo: "oculto" });
      return;
    }

    const supabase = createSupabaseBrowserClient();
    let cambiosAuth = 0;
    let activo = true;

    const { data } = supabase.auth.onAuthStateChange((_evento, sesion) => {
      cambiosAuth += 1;
      if (!activo) return;
      if (sesion?.user.email) {
        setEstado({ tipo: "autenticado", correo: sesion.user.email });
      } else {
        setEstado({ tipo: "oculto" });
      }
    });

    const alRestaurarPagina = (evento: PageTransitionEvent) => {
      if (!evento.persisted) return;
      void supabase.auth
        .getSession()
        .then(({ data: respuesta, error }) => {
          if (activo && (error || !respuesta.session)) {
            window.location.replace("/entrar");
          }
        })
        .catch(() => {
          if (activo) window.location.replace("/entrar");
        });
    };

    window.addEventListener("pageshow", alRestaurarPagina);

    void supabase.auth
      .getSession()
      .then(({ data: respuesta, error }) => {
        if (!activo || cambiosAuth > 0) return;
        if (error) {
          setEstado({ tipo: "error" });
        } else if (respuesta.session?.user.email) {
          setEstado({ tipo: "autenticado", correo: respuesta.session.user.email });
        } else {
          setEstado({ tipo: "oculto" });
        }
      })
      .catch(() => {
        if (activo && cambiosAuth === 0) setEstado({ tipo: "error" });
      });

    return () => {
      activo = false;
      window.removeEventListener("pageshow", alRestaurarPagina);
      data.subscription.unsubscribe();
    };
  }, [pathname]);

  return estado;
}

export function MarcoSesion() {
  const pathname = usePathname();
  const router = useRouter();
  const estado = useEstadoSesion(pathname);
  const [errorSalir, setErrorSalir] = useState(false);
  const [administrador, setAdministrador] = useState(false);
  const autenticado = estado.tipo === "autenticado";

  // SP9-A04: el enlace «Administración» solo si la API dice que la cuenta lo es (si falla, no sale).
  useEffect(() => {
    if (!autenticado) {
      setAdministrador(false);
      return;
    }
    let activo = true;
    void esAdministrador().then((resultado) => {
      if (activo) setAdministrador(resultado);
    });
    return () => {
      activo = false;
    };
  }, [autenticado]);

  async function salir() {
    setErrorSalir(false);
    try {
      const supabase = createSupabaseBrowserClient();
      await cerrarSesion(
        () => supabase.auth.signOut(),
        () => {
          router.replace("/entrar");
          router.refresh();
        },
      );
    } catch {
      setErrorSalir(true);
    }
  }

  if (estado.tipo === "error") {
    return (
      <Alert estado="error" role="alert" className="rounded-none">
        <AlertDescription>No se pudo verificar la sesión.</AlertDescription>
      </Alert>
    );
  }
  if (estado.tipo !== "autenticado") return null;

  return (
    <>
      <Barra
        correo={estado.correo}
        onSalir={salir}
        rutaSesion={pathname}
        administrador={administrador}
        cuota={<CuotaSesion key={pathname} />}
        cuotaMenu={<CuotaSesion key={`menu-${pathname}`} variante="menu" />}
      />
      {errorSalir ? (
        <Alert estado="error" role="alert" className="rounded-none">
          <AlertDescription>No se pudo cerrar la sesión. Inténtalo de nuevo.</AlertDescription>
        </Alert>
      ) : null}
    </>
  );
}

/** El pie (§9) en las pantallas con sesión; la portada y no-encontrado sin sesión pintan el suyo. */
export function PieSesion() {
  const pathname = usePathname();
  const estado = useEstadoSesion(pathname);
  if (estado.tipo !== "autenticado") return null;
  return <Pie conSesion />;
}
