import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { BadgeSeveridad, type Severidad } from "@/components/sentinels/badge-severidad";
import { Procedencia } from "@/components/sentinels/procedencia";
import { PropuestaCorreccion } from "@/components/sentinels/propuesta-correccion";
import type { Hallazgo } from "@/lib/tipos-hallazgo";
import { rutaVisible } from "@/lib/tablero";
import { admiteAlternativas, nombreRf } from "@/lib/tipos-problema";

const severidadBadge: Record<Hallazgo["severidad"], Severidad> = {
  crítica: "critica",
  alta: "alta",
  media: "media",
  baja: "baja",
};

export function DetalleHallazgo({
  proyectoId,
  hallazgo,
}: {
  proyectoId: string;
  hallazgo: Hallazgo;
}) {
  return (
    <Card className="animar-aparicion">
      <CardHeader>
        <CardTitle>Detalle del hallazgo</CardTitle>
        <CardDescription>
          <code>{rutaVisible(hallazgo.archivo)}:{hallazgo.linea}</code>
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-4">
        <div className="flex flex-wrap items-center gap-3">
          <BadgeSeveridad nivel={severidadBadge[hallazgo.severidad]} />
          <Procedencia origen="regla">Detectado por regla</Procedencia>
        </div>
        <dl className="grid gap-3 sm:grid-cols-2">
          <div>
            <dt className="text-meta font-medium text-texto-secundario">Regla</dt>
            <dd>{hallazgo.regla}</dd>
          </div>
          <div>
            <dt className="text-meta font-medium text-texto-secundario">Requisito funcional</dt>
            <dd>{nombreRf(hallazgo.rf)}</dd>
          </div>
          <div>
            <dt className="text-meta font-medium text-texto-secundario">Instrumento</dt>
            <dd>
              {hallazgo.instrumento.nombre} {hallazgo.instrumento.version}
            </dd>
          </div>
          <div>
            <dt className="text-meta font-medium text-texto-secundario">Versión del motor</dt>
            <dd>{hallazgo.version_motor}</dd>
          </div>
          <div>
            <dt className="text-meta font-medium text-texto-secundario">Estado</dt>
            <dd>{hallazgo.estado}</dd>
          </div>
        </dl>
        <p className="text-cuerpo">{hallazgo.mensaje}</p>
        {admiteAlternativas(hallazgo) ? (
          <PropuestaCorreccion proyectoId={proyectoId} hallazgo={hallazgo} />
        ) : (
          <p className="border-t border-borde pt-4 text-meta text-texto-secundario">
            Las alternativas con IA solo se proponen para archivos de Python (.py). Este hallazgo
            se corrige a mano en <code>{rutaVisible(hallazgo.archivo)}</code>.
          </p>
        )}
      </CardContent>
    </Card>
  );
}
