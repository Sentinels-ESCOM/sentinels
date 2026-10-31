import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Table, TableHead, TableCell, TableRow, TableBody, TableHeader } from "./table";

describe("Table densa con anchos fijos y truncado (SP6-A12.3)", () => {
  it("TableHead admite prop width fija y la asigna a los estilos inline", () => {
    const markup = renderToStaticMarkup(
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead width={96}>Severidad</TableHead>
            <TableHead width="30%">Archivo</TableHead>
            <TableHead>Mensaje</TableHead>
          </TableRow>
        </TableHeader>
      </Table>
    );

    expect(markup).toContain('width:96px');
    expect(markup).toContain('min-width:96px');
    expect(markup).toContain('width:30%');
    expect(markup).toContain('Severidad');
  });

  it("TableCell con truncado incluye title automático si es texto y aplica clase truncate", () => {
    const textoLargo = "api/tests/corpus/01_muy_largo_directorio_profundo_archivo.py";
    const markup = renderToStaticMarkup(
      <Table>
        <TableBody>
          <TableRow>
            <TableCell truncado>{textoLargo}</TableCell>
            <TableCell>Normal</TableCell>
          </TableRow>
        </TableBody>
      </Table>
    );

    expect(markup).toContain('truncate');
    expect(markup).toContain(`title="${textoLargo}"`);
    expect(markup).toContain('Normal');
    expect(markup).toContain('whitespace-nowrap');
  });
});
