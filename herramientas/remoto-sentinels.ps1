# remoto-sentinels.ps1 - arranca el control remoto de Claude Code sobre el repo
# de Sentinels (Proyecto ISSI) y, antes, comprueba que se pueda.
#
# v1.2 (07-oct-2026, S009): el ESTADO se lee como UTF-8 (PS 5.1 lo leia como ANSI).
# v1.1 (07-oct-2026, S009): el arbol sale de la carpeta del script, no de git
# (git rompia los acentos de la ruta en PowerShell 5.1).
# v1 (07-oct-2026, S009). Clonado de remoto-talos-v2.ps1 v3 (AdMe, 25-ago-2026),
# con tres cambios para este proyecto:
#   1. Vive en herramientas/, no en la raiz: el arbol es la carpeta padre del
#      script (comprobando que tenga .git\).
#   2. Registro cruzado: lee y escribe los marcadores en %LOCALAPPDATA%\claude-remotos
#      y tambien en %LOCALAPPDATA%\talos-remotos (si existe), para que el remoto de
#      Talos y el de Sentinels se reconozcan entre si en vez de leerse como intrusos.
#   3. Imprime el ESTADO del documento de prompts vigente (el de numero de sesion
#      mas alto en docs/) y el reporte mas reciente de docs/reportes/, para que Fer
#      vea ANTES de irse que el coordinador escribio al disco lo que cree que escribio
#      (instrucciones del proyecto, 3.4).
#
# Uso:  clic derecho -> "Ejecutar con PowerShell"   o    .\remoto-sentinels.ps1
#       .\remoto-sentinels.ps1 -SoloDiagnostico      corre el guard, imprime el
#                                                   veredicto y NO lanza nada.
#
# POR QUE EL GUARD PREGUNTA "ESTE ARBOL YA TIENE DUENO" Y NO "HAY PROCESOS CLAUDE":
# Windows no expone el directorio de trabajo de un proceso (Win32_Process trae
# CommandLine, ExecutablePath y ParentProcessId, no CurrentDirectory), asi que
# no se puede saber sobre que arbol trabaja cada agente. Se invierte la pregunta:
# cada remoto DECLARA su arbol al arrancar (marcador con PID + StartTime) y el
# guard lee esas declaraciones. Medido en Talos (25-ago-2026): la version que
# listaba todo proceso 'claude' mato el remoto del otro repo con su sesion.

param([switch]$SoloDiagnostico)

# --- 0. El arbol ---------------------------------------------------------------
# El script vive en <repo>\herramientas\: el arbol es la carpeta padre, y se
# comprueba que tenga .git\. NO se usa 'git rev-parse --show-toplevel' para esto:
# medido el 07-oct-2026, git devuelve la ruta en UTF-8 y PowerShell 5.1 la lee con
# la pagina de codigos de la consola, asi que 'INGENIERIA' con acento llega rota y
# Resolve-Path no la encuentra. Las rutas que ya vienen de PowerShell ($PSScriptRoot)
# no pasan por esa conversion.
$ARBOL = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
if (-not (Test-Path -LiteralPath (Join-Path $ARBOL '.git'))) {
    Write-Host ""
    Write-Host "  [X] $ARBOL no tiene .git\: este script tiene que vivir en <repo>\herramientas\." -ForegroundColor Red
    exit 1
}
Set-Location -LiteralPath $ARBOL

$MARCADOR_LOCAL = Join-Path $ARBOL '.git\remoto-activo.json'
$REGISTRO_DIRS  = @(
    (Join-Path $env:LOCALAPPDATA 'claude-remotos'),   # el de este proyecto (se crea)
    (Join-Path $env:LOCALAPPDATA 'talos-remotos')     # el de Talos (solo si existe)
)

Write-Host ""
Write-Host "  Control remoto - Sentinels (Proyecto ISSI)" -ForegroundColor Cyan
Write-Host "  ------------------------------------------" -ForegroundColor DarkGray
Write-Host "  Arbol: $ARBOL" -ForegroundColor DarkGray
if ($SoloDiagnostico) {
    Write-Host "  MODO DIAGNOSTICO - no se lanza nada" -ForegroundColor Magenta
}

# --- 1. Utilidades del marcador -----------------------------------------------

# El nombre del archivo en el registro cruzado sale del arbol, no del azar: dos
# corridas sobre el mismo arbol pisan el mismo archivo a proposito.
function Get-HashArbol([string]$ruta) {
    $norm = $ruta.TrimEnd('\').ToLowerInvariant()
    $md5  = [System.Security.Cryptography.MD5]::Create()
    $b    = $md5.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($norm))
    return (($b | ForEach-Object { $_.ToString('x2') }) -join '').Substring(0, 12)
}

# PID + StartTime SIEMPRE juntos. Windows recicla PIDs: un marcador viejo cuyo
# PID haya sido reasignado reclamaria un proceso ajeno como propio, en silencio.
function Test-MarcadorVivo($m) {
    $p = Get-Process -Id $m.pid -ErrorAction SilentlyContinue
    if (-not $p) {
        return [pscustomobject]@{ Vivo = $false; Verificado = $true; Motivo = 'el PID ya no existe' }
    }
    $inicio = $null
    try { $inicio = $p.StartTime.ToString('o') } catch { }
    if (-not $inicio) {
        # Sin StartTime legible no se puede verificar: NO explica procesos ajenos
        # (cae al cajon de "nadie lo reclama" y se pregunta). Falla cerrado.
        return [pscustomobject]@{ Vivo = $true; Verificado = $false; Motivo = 'StartTime no legible' }
    }
    if ($inicio -ne $m.inicio) {
        return [pscustomobject]@{ Vivo = $false; Verificado = $true; Motivo = 'PID reciclado (StartTime distinto)' }
    }
    return [pscustomobject]@{ Vivo = $true; Verificado = $true; Motivo = 'vivo' }
}

function Get-Marcadores {
    $rutas = @()
    if (Test-Path -LiteralPath $MARCADOR_LOCAL) { $rutas += $MARCADOR_LOCAL }
    foreach ($dir in $REGISTRO_DIRS) {
        if (Test-Path -LiteralPath $dir) {
            $rutas += (Get-ChildItem -LiteralPath $dir -Filter '*.json' -ErrorAction SilentlyContinue).FullName
        }
    }
    $vistos = @{}
    $out    = @()
    foreach ($r in ($rutas | Where-Object { $_ })) {
        # Un marcador ilegible es un marcador rancio: se limpia igual.
        $m = $null
        try { $m = Get-Content -LiteralPath $r -Raw -ErrorAction Stop | ConvertFrom-Json } catch { }
        if (-not $m -or -not $m.pid -or -not $m.arbol) {
            $out += [pscustomobject]@{ Archivo = $r; Marcador = $null; Ilegible = $true }
            continue
        }
        # El local y sus copias en los registros son el MISMO marcador: una sola vez.
        $clave = "$($m.pid)|$($m.inicio)"
        if ($vistos.ContainsKey($clave)) { continue }
        $vistos[$clave] = $true
        $out += [pscustomobject]@{ Archivo = $r; Marcador = $m; Ilegible = $false }
    }
    return $out
}

function Remove-Marcador([string]$archivo) {
    Remove-Item -LiteralPath $archivo -Force -ErrorAction SilentlyContinue
}

# --- 2. Este arbol ya tiene dueno? --------------------------------------------
# Se excluye SOLO lo demostrado que no es un agente: la app de escritorio, por su
# ruta (Electron levanta ~8 procesos 'claude'). Todo lo demas -- incluido un
# proceso cuya ruta no se pueda leer -- sigue avisando. Falla CERRADO.

$RUTA_APP_ESCRITORIO = '*\WindowsApps\Claude_*\app\Claude.exe'

$procesos = @(Get-Process -Name claude -ErrorAction SilentlyContinue)
$app      = @($procesos | Where-Object { $_.Path -like    $RUTA_APP_ESCRITORIO })
$agentes  = @($procesos | Where-Object { $_.Path -notlike $RUTA_APP_ESCRITORIO })

if ($app.Count -gt 0) {
    Write-Host ""
    Write-Host "  [i] Ignorados $($app.Count) proceso(s) de la app de escritorio - no son agentes." -ForegroundColor DarkGray
}

# Ascendencia completa (Win32_Process si expone ParentProcessId). El marcador
# guarda el PID de ESTE PowerShell y 'claude remote-control' es HIJO suyo, asi que
# un marcador explica a sus descendientes, no a la raiz del grupo de agentes.
$ppid = @{}
foreach ($w in @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)) {
    $ppid[[int]$w.ProcessId] = [int]$w.ParentProcessId
}
$idsAgente = @{}
foreach ($a in $agentes) { $idsAgente[[int]$a.Id] = $true }

function Get-RaizAgente([int]$id) {
    $actual = $id
    $saltos = 0
    while ($saltos -lt 32) {
        $padre = $ppid[$actual]
        if (-not $padre -or -not $idsAgente.ContainsKey($padre)) { return $actual }
        $actual = $padre
        $saltos++
    }
    return $actual
}

function Test-Desciende([int]$id, [int]$ancestro) {
    $actual = $id
    $saltos = 0
    while ($saltos -lt 64) {
        if ($actual -eq $ancestro) { return $true }
        $padre = $ppid[$actual]
        if (-not $padre -or $padre -eq 0 -or $padre -eq $actual) { return $false }
        $actual = $padre
        $saltos++
    }
    return $false
}

# --- 3. Leer marcadores, limpiar los rancios ----------------------------------
$marcadores = @(Get-Marcadores)
$vivos      = @()
$rancios    = @()

foreach ($e in $marcadores) {
    if ($e.Ilegible) {
        $rancios += [pscustomobject]@{ Archivo = $e.Archivo; Pid = '?'; Arbol = '[ilegible]'; Motivo = 'archivo ilegible o incompleto' }
        continue
    }
    $v = Test-MarcadorVivo $e.Marcador
    if ($v.Vivo) {
        $vivos += [pscustomobject]@{
            Archivo = $e.Archivo; Pid = [int]$e.Marcador.pid; Arbol = $e.Marcador.arbol
            Inicio  = $e.Marcador.inicio; Host = $e.Marcador.host; Verificado = $v.Verificado
        }
    } else {
        $rancios += [pscustomobject]@{ Archivo = $e.Archivo; Pid = $e.Marcador.pid; Arbol = $e.Marcador.arbol; Motivo = $v.Motivo }
    }
}

# El caso RANCIO es obligatorio: sin el, matar un remoto a lo bruto deja el arbol
# bloqueado para siempre.
if ($rancios.Count -gt 0) {
    Write-Host ""
    foreach ($r in $rancios) {
        Write-Host "  [i] Marcador rancio: PID $($r.Pid) - $($r.Motivo). Se limpia y se sigue." -ForegroundColor DarkGray
        Write-Host "      $($r.Archivo)" -ForegroundColor DarkGray
        Remove-Marcador $r.Archivo
    }
}

# --- 4. Los cuatro desenlaces -------------------------------------------------
$arbolNorm  = $ARBOL.TrimEnd('\').ToLowerInvariant()
$mismoArbol = @($vivos | Where-Object { $_.Arbol.TrimEnd('\').ToLowerInvariant() -eq $arbolNorm })
$otroArbol  = @($vivos | Where-Object { $_.Arbol.TrimEnd('\').ToLowerInvariant() -ne $arbolNorm -and $_.Verificado })

# (a) Marcador vivo de ESTE arbol -> se para, y se dice COMO SALIR.
if ($mismoArbol.Count -gt 0) {
    $m = $mismoArbol[0]
    Write-Host ""
    Write-Host "  [X] Este arbol YA tiene un control remoto activo." -ForegroundColor Red
    Write-Host "      PID $($m.Pid), arrancado $($m.Inicio) en $($m.Host)" -ForegroundColor Red
    Write-Host "      Arbol: $($m.Arbol)" -ForegroundColor Red
    Write-Host ""
    Write-Host "      COMO SALIR - una de estas dos:" -ForegroundColor Yellow
    Write-Host "       1. Usa el que ya esta corriendo (es el mismo repo: no hace falta otro)." -ForegroundColor Yellow
    Write-Host "       2. Cierra esa ventana con Ctrl+C y vuelve a correr esto." -ForegroundColor Yellow
    Write-Host "          Si esa ventana ya no existe, el marcador es rancio y se limpia solo" -ForegroundColor Yellow
    Write-Host "          en la siguiente corrida." -ForegroundColor Yellow
    exit 1
}

# (b) Procesos explicados por un marcador vivo de OTRO arbol (p. ej. Talos) -> se
#     informa y NO se pregunta.
$explicados = @{}
foreach ($m in $otroArbol) {
    foreach ($a in $agentes) {
        if (Test-Desciende ([int]$a.Id) ([int]$m.Pid)) { $explicados[[int]$a.Id] = $m }
    }
}
if ($otroArbol.Count -gt 0) {
    Write-Host ""
    foreach ($m in $otroArbol) {
        $mios = @($explicados.GetEnumerator() | Where-Object { $_.Value.Pid -eq $m.Pid })
        Write-Host "  [i] Control remoto de OTRO ambito, conocido - no se pisan." -ForegroundColor DarkGray
        Write-Host "      Ambito: $($m.Arbol)" -ForegroundColor DarkGray
        Write-Host "      PID $($m.Pid) desde $($m.Inicio) - explica $($mios.Count) proceso(s) mas." -ForegroundColor DarkGray
    }
}

# (c) Lo que NADIE reclama -> se pregunta. Lista blanca, no negra.
$huerfanos = @($agentes | Where-Object { -not $explicados.ContainsKey([int]$_.Id) })

# La senal que si mide ESTE arbol: algo a media operacion de git.
$lock = Test-Path -LiteralPath (Join-Path $ARBOL '.git\index.lock')
if ($lock) {
    Write-Host ""
    Write-Host "  [!] Hay un .git\index.lock: algo esta a media operacion de git en este arbol." -ForegroundColor Red
}

if ($huerfanos.Count -gt 0 -or $lock) {
    Write-Host ""
    if ($huerfanos.Count -gt 0) {
        $grupos = $huerfanos | Group-Object { Get-RaizAgente ([int]$_.Id) }
        Write-Host "  [!] $($huerfanos.Count) proceso(s) 'claude' que nadie reclama, en $($grupos.Count) grupo(s):" -ForegroundColor Yellow
        foreach ($g in $grupos) {
            Write-Host "      - grupo de PID $($g.Name) ($($g.Count) proceso(s)):" -ForegroundColor Yellow
            foreach ($p in $g.Group) {
                $ruta = if ($p.Path) { $p.Path } else { '[ruta no legible - se avisa por si acaso]' }
                Write-Host "          PID $($p.Id)  $ruta" -ForegroundColor Yellow
            }
        }
        Write-Host "      Si trabajan sobre OTRO arbol, esta bien: arboles distintos no se pisan." -ForegroundColor Yellow
        Write-Host "      Si alguno trabaja sobre ESTE repo, NO continues: en spawn mode same-dir" -ForegroundColor Yellow
        Write-Host "      dos agentes comparten el arbol y se pisan." -ForegroundColor Yellow
        Write-Host "      (Puede ser la sesion de Code de AYER que sigue conectada: cierrala primero." -ForegroundColor DarkGray
        Write-Host "       Una sola sesion de Code por arbol, incluidas las dormidas.)" -ForegroundColor DarkGray
    }
    if ($SoloDiagnostico) {
        Write-Host "      [diagnostico] aqui se preguntaria: Continuar de todos modos? (s/N)" -ForegroundColor Magenta
    } else {
        $r = Read-Host "      Continuar de todos modos? (s/N)"
        if ($r -ne 's' -and $r -ne 'S') { Write-Host "  Cancelado." -ForegroundColor DarkGray; exit 1 }
    }
} elseif ($otroArbol.Count -eq 0) {
    Write-Host ""
    Write-Host "  [ok] Nadie mas sobre este arbol." -ForegroundColor Green
}

# --- 5. Estado del arbol que heredaran las sesiones ---------------------------
$rama  = (git rev-parse --abbrev-ref HEAD 2>$null)
$sha   = (git rev-parse --short HEAD 2>$null)
$sucio = git status --porcelain 2>$null

Write-Host ""
if ($rama) { Write-Host "  Rama : $rama ($sha)" }
else       { Write-Host "  Rama : [no se pudo leer git desde aqui]" -ForegroundColor Yellow }

if ($sucio) {
    $n = ($sucio | Measure-Object).Count
    Write-Host "  Arbol: $n archivo(s) sin commitear" -ForegroundColor Yellow
    Write-Host "         Las sesiones remotas arrancan sobre este estado. Si es algo del coordinador" -ForegroundColor DarkGray
    Write-Host "         (un insumo escrito por el puente), el prompt tiene que nombrarlo." -ForegroundColor DarkGray
    $sucio | Select-Object -First 10 | ForEach-Object { Write-Host "         $_" -ForegroundColor DarkGray }
    if ($n -gt 10) { Write-Host "         ... y $($n - 10) mas" -ForegroundColor DarkGray }
} else {
    Write-Host "  Arbol: limpio" -ForegroundColor Green
}

# --- 6. Lo que va a leer Code: el ESTADO del documento de prompts vigente -----
# El selector es el mismo que el de CLAUDE.md: el prompts-S<NNN>-*.md de numero de
# sesion MAS ALTO en docs/, nunca el mas reciente por fecha. Se imprime el bloque
# ESTADO tal cual, para que Fer compare el sello con el que el coordinador dijo
# haber escrito. Si no coinciden, el puente fallo y no hay que irse todavia.
$docs = Join-Path $ARBOL 'docs'
$promptsDocs = @(Get-ChildItem -LiteralPath $docs -Filter 'prompts-S*.md' -ErrorAction SilentlyContinue |
    ForEach-Object {
        if ($_.Name -match '^prompts-S(\d{3})-') {
            [pscustomobject]@{ Archivo = $_; Sesion = [int]$Matches[1] }
        }
    } | Sort-Object Sesion -Descending)

Write-Host ""
if ($promptsDocs.Count -eq 0) {
    Write-Host "  Prompts: ningun docs\prompts-S*.md - 'ejecuta el siguiente prompt' no tiene que leer." -ForegroundColor Yellow
} else {
    $vigente = $promptsDocs[0]
    $empate  = @($promptsDocs | Where-Object { $_.Sesion -eq $vigente.Sesion })
    Write-Host "  Prompts: $($vigente.Archivo.Name)  (S$('{0:d3}' -f $vigente.Sesion); mtime $($vigente.Archivo.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')))" -ForegroundColor Cyan
    if ($empate.Count -gt 1) {
        Write-Host "  [!] Hay $($empate.Count) documentos con el mismo numero de sesion: Code se detendra y preguntara." -ForegroundColor Yellow
        $empate | ForEach-Object { Write-Host "      $($_.Archivo.Name)" -ForegroundColor Yellow }
    }
    $lineas = @(Get-Content -LiteralPath $vigente.Archivo.FullName -Encoding UTF8 -ErrorAction SilentlyContinue)
    $i = -1
    for ($k = 0; $k -lt $lineas.Count; $k++) {
        if ($lineas[$k] -like '## ESTADO*') { $i = $k; break }
    }
    if ($i -ge 0) {
        $j = $i
        while ($j -lt $lineas.Count -and $j -lt ($i + 12) -and -not ($j -gt $i -and $lineas[$j] -like '## *') -and $lineas[$j] -notlike '---*') {
            Write-Host "     | $($lineas[$j])" -ForegroundColor Gray
            $j++
        }
    } else {
        Write-Host "  [!] El documento no tiene bloque '## ESTADO': Code no puede dar el acuse." -ForegroundColor Yellow
    }
}

# El reporte mas reciente de docs/reportes/ es la pierna 2 de la regla de paro:
# si es posterior al sello de arriba, Code se va a detener (y hace bien).
$reportes = Join-Path $ARBOL 'docs\reportes'
$ultimo = Get-ChildItem -LiteralPath $reportes -Filter '*.md' -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($ultimo) {
    Write-Host "  Reporte mas reciente: $($ultimo.Name)  (mtime $($ultimo.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')))" -ForegroundColor DarkGray
} else {
    Write-Host "  Reportes: docs\reportes\ sin reportes (solo .gitkeep) - no hay entrega esperando." -ForegroundColor DarkGray
}

if ($SoloDiagnostico) {
    Write-Host ""
    Write-Host "  [diagnostico] veredicto: SE PODRIA ARRANCAR. No se lanza nada." -ForegroundColor Magenta
    Write-Host ""
    exit 0
}

# --- 7. Lo que el script NO puede comprobar por ti -----------------------------
Write-Host ""
Write-Host "  Antes de irte, a mano:" -ForegroundColor DarkGray
Write-Host "   - laptop enchufada y con la suspension desactivada" -ForegroundColor DarkGray
Write-Host "   - el chat del coordinador abierto desde ESTA laptop con la carpeta Proyecto\ conectada" -ForegroundColor DarkGray
Write-Host "   - la sesion de Code de ayer cerrada; una sola por arbol" -ForegroundColor DarkGray
Write-Host "   - no abrir Claude Code en la terminal de VS Code mientras esto corra" -ForegroundColor DarkGray
Write-Host "   - el sello de arriba es el que el coordinador acaba de escribir (si no, el puente fallo)" -ForegroundColor DarkGray
Write-Host "   - deja ESTA ventana abierta (minimizada esta bien). Ctrl+C la detiene." -ForegroundColor DarkGray
Write-Host ""

# --- 8. Declarar el arbol y arrancar ------------------------------------------
# El marcador se escribe ANTES de lanzar y se borra en el finally, para que
# Ctrl+C tambien limpie. Vive en .git\ a proposito: git nunca lo mira. Se copia
# a los dos registros para que el remoto de Talos tambien lo vea.
$marcador = [pscustomobject]@{
    pid    = $PID
    arbol  = $ARBOL
    inicio = (Get-Process -Id $PID).StartTime.ToString('o')
    host   = $env:COMPUTERNAME
}
$nombreRegistro = "{0}.json" -f (Get-HashArbol $ARBOL)
$copiasRegistro = @()
$copiasRegistro += (Join-Path $REGISTRO_DIRS[0] $nombreRegistro)
if (Test-Path -LiteralPath $REGISTRO_DIRS[1]) {
    $copiasRegistro += (Join-Path $REGISTRO_DIRS[1] $nombreRegistro)
}

try {
    $json = $marcador | ConvertTo-Json -Compress
    Set-Content -LiteralPath $MARCADOR_LOCAL -Value $json -Encoding utf8
    if (-not (Test-Path -LiteralPath $REGISTRO_DIRS[0])) {
        New-Item -ItemType Directory -Path $REGISTRO_DIRS[0] -Force | Out-Null
    }
    foreach ($c in $copiasRegistro) {
        Set-Content -LiteralPath $c -Value $json -Encoding utf8
    }

    claude remote-control --spawn=same-dir
}
finally {
    Remove-Marcador $MARCADOR_LOCAL
    foreach ($c in $copiasRegistro) { Remove-Marcador $c }
}
