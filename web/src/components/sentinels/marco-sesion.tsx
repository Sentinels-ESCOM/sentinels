"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Barra } from "@/components/sentinels/barra";
import { CuotaSesion } from "@/components/sentinels/cuota-sesion";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";
import { cerrarSesion } from "@/lib/supabase/cerrar-sesion";

type EstadoSesion =
  | { tipo: "oculto" }
  | { tipo: "autenticado"; correo: string }
  | { tipo: "error" };

function requiereEncabezado(ruta: string) {
  return (
    ruta === "/proyectos" ||
    ruta.startsWith("/proyectos/") ||
    ruta === "/ajustes" ||
    ruta.startsWith("/ajustes/")
  );
}

export function MarcoSesion() {
  const pathname = usePathname();
  const router = useRouter();
  const [estado, setEstado] = useState<EstadoSesion>({ tipo: "oculto" });
  const [errorSalir, setErrorSalir] = useState(false);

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
        cuota={<CuotaSesion key={pathname} />}
      />
      {errorSalir ? (
        <Alert estado="error" role="alert" className="rounded-none">
          <AlertDescription>No se pudo cerrar la sesión. Inténtalo de nuevo.</AlertDescription>
        </Alert>
      ) : null}
    </>
  );
}
