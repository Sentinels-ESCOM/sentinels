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
          <code>{hallazgo.archivo}:{hallazgo.linea}</code>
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
            <dd>{hallazgo.rf}</dd>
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
        <PropuestaCorreccion proyectoId={proyectoId} hallazgo={hallazgo} />
      </CardContent>
    </Card>
  );
}
