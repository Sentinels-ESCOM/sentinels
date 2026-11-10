import type { RespuestaAlternativas } from "@/lib/alternativas";

const METADATOS = {
  modelo: "proveedor-simulado",
  version: "s7-fixture-1",
  tokens: { total: 640 },
  pruebas: { origen: "ia", archivo: "pruebas_generadas.py" },
} as const;

export const unaAlternativa = {
  ...METADATOS,
  razon_una_sola: "Solo existe una forma razonable de corregir el hallazgo sin cambiar el resultado esperado.",
  alternativas: [
    {
      id: "alt-1",
      diff: "--- archivo-ejemplo.py\n+++ archivo-ejemplo.py\n@@ -1,1 +1,1 @@\n-resultado = entrada\n+resultado = normalizar(entrada)",
      explicacion: {
        que_cambia: "Normaliza la entrada antes de calcular el resultado.",
        por_que_resuelve: "Evita que el valor sin validar active el hallazgo.",
        que_conserva: "Conserva el resultado para entradas válidas.",
      },
      veredicto: {
        cumple: true,
        resumen: "Cumple 3 de 3",
        criterios: [
          { nombre: "Se lee sin errores", cumple: true, detalle: "La propuesta conserva sintaxis válida." },
          { nombre: "La regla ya no salta", cumple: true, detalle: "El patrón señalado deja de aparecer." },
          { nombre: "No aparece nada nuevo", cumple: true, detalle: "No agrega otros hallazgos." },
        ],
      },
      validacion: {
        estado: "conserva",
        pasan_original: 2,
        pasan_corregido: 2,
        total: 2,
        rotas: [],
        motivo: null,
      },
      lineas_cambiadas: 1,
      recomendada: true,
    },
  ],
} satisfies RespuestaAlternativas;

export const dosAlternativas = {
  ...METADATOS,
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-1",
      recomendada: true,
    },
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-2",
      diff: "--- archivo-ejemplo.py\n+++ archivo-ejemplo.py\n@@ -1,1 +1,2 @@\n-resultado = entrada\n+entrada = normalizar(entrada)\n+resultado = entrada",
      explicacion: {
        que_cambia: "Separa la normalización en una instrucción previa.",
        por_que_resuelve: "Hace explícita la operación que evita el hallazgo.",
        que_conserva: "Mantiene el mismo valor final para entradas válidas.",
      },
      lineas_cambiadas: 2,
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

export const tresAlternativas = {
  ...METADATOS,
  razon_una_sola: null,
  alternativas: [
    ...dosAlternativas.alternativas,
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-3",
      diff: "--- archivo-ejemplo.py\n+++ archivo-ejemplo.py\n@@ -1,1 +1,1 @@\n-resultado = entrada\n+resultado = validar_y_normalizar(entrada)",
      explicacion: {
        que_cambia: "Usa una función auxiliar para validar y normalizar la entrada.",
        por_que_resuelve: "Centraliza la comprobación que requiere la regla.",
        que_conserva: "Conserva la salida normalizada del flujo principal.",
      },
      lineas_cambiadas: 1,
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

export const ningunaRecomendable = {
  ...METADATOS,
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-1",
      validacion: {
        estado: "rompe",
        pasan_original: 2,
        pasan_corregido: 1,
        total: 2,
        rotas: ["test_conserva_orden"],
        motivo: null,
      },
      recomendada: false,
    },
    {
      ...dosAlternativas.alternativas[1],
      id: "alt-2",
      validacion: {
        estado: "rompe",
        pasan_original: 2,
        pasan_corregido: 0,
        total: 2,
        rotas: ["test_conserva_orden", "test_conserva_tipo"],
        motivo: null,
      },
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

export const ningunaRecomendadaSinValidar = {
  ...METADATOS,
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-1",
      validacion: {
        estado: "no se pudo validar",
        pasan_original: 0,
        pasan_corregido: 0,
        total: 0,
        rotas: [],
        motivo: "El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo.",
      },
      recomendada: false,
    },
    {
      ...dosAlternativas.alternativas[1],
      id: "alt-2",
      validacion: {
        estado: "no se pudo validar",
        pasan_original: 0,
        pasan_corregido: 0,
        total: 0,
        rotas: [],
        motivo: "El entorno aislado no está disponible en el servidor. La revisión sin ejecutar sí se hizo.",
      },
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

export const alternativaSinRecomendar = {
  ...unaAlternativa,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      veredicto: {
        ...unaAlternativa.alternativas[0].veredicto,
        cumple: false,
        resumen: "No cumple 2 de 3",
        criterios: [
          unaAlternativa.alternativas[0].veredicto.criterios[0],
          {
            ...unaAlternativa.alternativas[0].veredicto.criterios[1],
            cumple: false,
            detalle: "La regla todavía se activa.",
          },
          {
            ...unaAlternativa.alternativas[0].veredicto.criterios[2],
            cumple: false,
            detalle: "La propuesta introduce un hallazgo nuevo.",
          },
        ],
      },
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

export const dosAlternativasUnaNoRecomendadaPorRevision = {
  ...dosAlternativas,
  alternativas: [
    dosAlternativas.alternativas[0],
    {
      ...dosAlternativas.alternativas[1],
      veredicto: {
        ...dosAlternativas.alternativas[1].veredicto,
        cumple: false,
        resumen: "No cumple 2 de 3",
        criterios: [
          unaAlternativa.alternativas[0].veredicto.criterios[0],
          {
            ...unaAlternativa.alternativas[0].veredicto.criterios[1],
            cumple: false,
            detalle: "La regla todavía se activa.",
          },
          {
            ...unaAlternativa.alternativas[0].veredicto.criterios[2],
            cumple: false,
            detalle: "La propuesta introduce un hallazgo nuevo.",
          },
        ],
      },
    },
  ],
} satisfies RespuestaAlternativas;

export const alternativasMezclaValidacion = {
  ...METADATOS,
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-rompe",
      validacion: {
        estado: "rompe",
        pasan_original: 2,
        pasan_corregido: 1,
        total: 2,
        rotas: ["test_conserva_orden"],
        motivo: null,
      },
      recomendada: false,
    },
    {
      ...dosAlternativas.alternativas[1],
      id: "alt-sin-validar",
      validacion: {
        estado: "no se pudo validar",
        pasan_original: 0,
        pasan_corregido: 0,
        total: 0,
        rotas: [],
        motivo: "El entorno aislado no se pudo iniciar para esta alternativa.",
      },
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

const diffLargo = [
  "--- modulo-ejemplo.py",
  "+++ modulo-ejemplo.py",
  "@@ -1,10 +1,16 @@",
  "-valor = entrada",
  "+entrada_limpia = normalizar(entrada)",
  "+resultado = transformar(entrada_limpia)",
  "+registrar(resultado)",
  " contexto uno",
  " contexto dos",
  " contexto tres",
  " contexto cuatro",
  " contexto cinco",
  " contexto seis",
].join("\n");

// SP7-A17: el archivo de pruebas trae contenido con líneas largas y la segunda alternativa rompe
// pruebas de nombre largo, para que la prueba de desbordamiento cubra también la evidencia.
const archivoPruebasLargo = [
  "from modulo_ejemplo import normalizar, transformar, registrar",
  "",
  "def test_la_transformacion_de_una_entrada_muy_larga_conserva_el_orden_de_los_elementos_procesados():",
  "    assert transformar(normalizar(\"una entrada de ejemplo con muchos caracteres para ocupar todo el ancho\")) is not None",
  "",
  "def test_el_registro_del_resultado_final_no_cambia_el_valor_que_devuelve_la_funcion_principal():",
  "    assert registrar(\"valor\") is None",
].join("\n");

export const tresAlternativasLargas = {
  ...METADATOS,
  pruebas: { origen: "ia", archivo: archivoPruebasLargo },
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-larga-1",
      diff: diffLargo,
      explicacion: {
        que_cambia: "Esta explicación deliberadamente larga describe con detalle el cambio de preparación, validación y transformación de la entrada para comprobar que el contenido de la tarjeta conserva el ancho disponible sin provocar desbordamiento horizontal.",
        por_que_resuelve: "La alternativa separa la normalización de la operación principal, elimina la condición detectada por el analizador y conserva una secuencia de pasos explícita que puede revisarse antes de aceptar el cambio.",
        que_conserva: "El flujo conserva el resultado esperado, el orden de las operaciones y la posibilidad de registrar el valor final, aunque el diff ocupe muchas líneas y los textos sean extensos.",
      },
      lineas_cambiadas: 3,
      recomendada: true,
    },
    {
      ...dosAlternativas.alternativas[1],
      id: "alt-larga-2",
      diff: `${diffLargo}\n+resultado = revisar(resultado)`,
      validacion: {
        estado: "rompe",
        pasan_original: 2,
        pasan_corregido: 0,
        total: 2,
        rotas: [
          "test_la_transformacion_de_una_entrada_muy_larga_conserva_el_orden_de_los_elementos_procesados",
          "test_el_registro_del_resultado_final_no_cambia_el_valor_que_devuelve_la_funcion_principal",
        ],
        motivo: "rompe 2 pruebas",
      },
      explicacion: {
        que_cambia: "Añade una revisión posterior y conserva el procesamiento en pasos separados con nombres descriptivos.",
        por_que_resuelve: "La revisión posterior evita que el valor transformado vuelva a activar el patrón ineficiente detectado en el flujo de ejemplo.",
        que_conserva: "Conserva el resultado normalizado, el registro del valor y el orden observable de las operaciones principales.",
      },
      lineas_cambiadas: 4,
      recomendada: false,
    },
    {
      ...tresAlternativas.alternativas[2],
      id: "alt-larga-3",
      diff: `${diffLargo}\n+resultado = finalizar(resultado)\n+auditar(resultado)`,
      explicacion: {
        que_cambia: "Agrupa la validación final y la auditoría en dos pasos adicionales después de transformar la entrada.",
        por_que_resuelve: "Los pasos explícitos hacen visible la comprobación que necesita el hallazgo y permiten revisar el resultado antes de terminar.",
        que_conserva: "Conserva la salida transformada y documenta el recorrido completo del ejemplo sin depender de datos de un proyecto real.",
      },
      lineas_cambiadas: 5,
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

// SP7-A17: «¿Por qué funciona?». El archivo de pruebas viene como contenido (el esquema admite
// «nombre o contenido») para poder desplegarlo; trae 3 pruebas, las mismas que cuenta `total`.
const archivoTresPruebas = [
  "from ventas import buscar_clientes",
  "",
  "def test_encuentra_por_parte_del_nombre():",
  "    assert buscar_clientes(\"ana\")",
  "",
  "def test_busqueda_sin_distinguir_mayusculas():",
  "    assert buscar_clientes(\"ANA\") == buscar_clientes(\"ana\")",
  "",
  "def test_resultados_ordenados_por_nombre():",
  "    nombres = [c[1] for c in buscar_clientes(\"a\")]",
  "    assert nombres == sorted(nombres)",
].join("\n");

export const conservaYRompe = {
  ...METADATOS,
  pruebas: { origen: "ia", archivo: archivoTresPruebas },
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-1",
      validacion: {
        estado: "conserva",
        pasan_original: 3,
        pasan_corregido: 3,
        total: 3,
        rotas: [],
        motivo: null,
      },
      recomendada: true,
    },
    {
      ...dosAlternativas.alternativas[1],
      id: "alt-2",
      validacion: {
        estado: "rompe",
        pasan_original: 3,
        pasan_corregido: 1,
        total: 3,
        rotas: ["test_busqueda_sin_distinguir_mayusculas", "test_resultados_ordenados_por_nombre"],
        motivo: "rompe 2 pruebas",
      },
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;

export const sinEntornoAislado = {
  ...METADATOS,
  pruebas: null,
  razon_una_sola: null,
  alternativas: [
    {
      ...unaAlternativa.alternativas[0],
      id: "alt-1",
      validacion: {
        estado: "no se pudo validar",
        pasan_original: 0,
        pasan_corregido: 0,
        total: 0,
        rotas: [],
        motivo: "entorno aislado apagado",
      },
      recomendada: false,
    },
    {
      ...dosAlternativas.alternativas[1],
      id: "alt-2",
      validacion: {
        estado: "no se pudo validar",
        pasan_original: 0,
        pasan_corregido: 0,
        total: 0,
        rotas: [],
        motivo: "entorno aislado apagado",
      },
      recomendada: false,
    },
  ],
} satisfies RespuestaAlternativas;
