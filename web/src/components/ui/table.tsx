"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

// design/componentes.md § Table (densa): fila 32 px, celda 0/12, cabecera fija de
// 32 px. Toda celda que trunca lleva `title` con el texto completo; los anchos van
// en el <th>.
function Table({ className, ...props }: React.ComponentProps<"table">) {
  return (
    <div
      data-slot="table-container"
      className="relative w-full overflow-auto"
    >
      <table
        data-slot="table"
        className={cn("w-full caption-bottom text-cuerpo tabular-nums", className)}
        {...props}
      />
    </div>
  )
}

function TableHeader({ className, ...props }: React.ComponentProps<"thead">) {
  return (
    <thead
      data-slot="table-header"
      className={cn("sticky top-0 z-10 bg-superficie-suave [&_tr]:border-b [&_tr]:border-borde", className)}
      {...props}
    />
  )
}

function TableBody({ className, ...props }: React.ComponentProps<"tbody">) {
  return (
    <tbody
      data-slot="table-body"
      className={cn("bg-superficie [&_tr:last-child]:border-0", className)}
      {...props}
    />
  )
}

function TableFooter({ className, ...props }: React.ComponentProps<"tfoot">) {
  return (
    <tfoot
      data-slot="table-footer"
      className={cn(
        "border-t border-borde bg-superficie-suave font-medium [&>tr]:last:border-b-0",
        className
      )}
      {...props}
    />
  )
}

function TableRow({ className, ...props }: React.ComponentProps<"tr">) {
  return (
    <tr
      data-slot="table-row"
      className={cn(
        "h-8 border-b border-borde transition-colors duration-(--duracion-rapida) ease-marca hover:bg-superficie-suave data-[state=selected]:bg-acento-suave",
        className
      )}
      {...props}
    />
  )
}

interface TableHeadProps extends React.ComponentProps<"th"> {
  width?: number | string;
}

function TableHead({ className, width, style, ...props }: TableHeadProps) {
  const mergedStyle: React.CSSProperties = {
    ...style,
    ...(width !== undefined ? { width, minWidth: width, maxWidth: width } : {}),
  };

  return (
    <th
      data-slot="table-head"
      style={mergedStyle}
      className={cn(
        "h-8 px-3 text-left align-middle text-meta font-medium whitespace-nowrap text-texto-terciario",
        className
      )}
      {...props}
    />
  )
}

interface TableCellProps extends React.ComponentProps<"td"> {
  truncado?: boolean;
}

function TableCell({ className, truncado, children, title, ...props }: TableCellProps) {
  const computedTitle =
    title ?? (truncado && typeof children === "string" ? children : undefined);

  return (
    <td
      data-slot="table-cell"
      title={computedTitle}
      className={cn(
        "px-3 py-0 align-middle text-texto",
        truncado ? "truncate max-w-0" : "whitespace-nowrap",
        className
      )}
      {...props}
    >
      {children}
    </td>
  )
}

function TableCaption({
  className,
  ...props
}: React.ComponentProps<"caption">) {
  return (
    <caption
      data-slot="table-caption"
      className={cn("mt-3 text-meta text-texto-terciario", className)}
      {...props}
    />
  )
}

export {
  Table,
  TableHeader,
  TableBody,
  TableFooter,
  TableHead,
  TableRow,
  TableCell,
  TableCaption,
}
