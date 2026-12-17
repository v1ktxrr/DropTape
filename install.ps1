param(
  [string]$ExtensionId = ""
)

$ErrorActionPreference = "Stop"

if ($ExtensionId -and $ExtensionId -notmatch '^[a-p]{32}$') {
  Write-Host "Erro: ID de extensão inválido ('$ExtensionId')." -ForegroundColor Red
  Write-Host "Uso: .\install.ps1 [EXTENSION_ID]"
  exit 1
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallerPath = Join-Path $ScriptDir "native-host\installer.py"

if (-not (Test-Path -LiteralPath $InstallerPath)) {
  Write-Host "Erro: $InstallerPath não encontrado." -ForegroundColor Red
  exit 1
}

function Resolve-RealPython {
  $candidates = @(
    @{ Cmd = "py"; Args = @("-3") },
    @{ Cmd = "python"; Args = @() },
    @{ Cmd = "python3"; Args = @() }
  )

  foreach ($cand in $candidates) {
    $cmdInfo = Get-Command $cand.Cmd -ErrorAction SilentlyContinue
    if (-not $cmdInfo) { continue }
    try {
      $probeArgs = @($cand.Args) + @("-c", "import sys; assert sys.version_info >= (3, 9); print(sys.executable)")
      $out = & $cmdInfo.Source @probeArgs 2>$null
      if ($LASTEXITCODE -ne 0 -or -not $out) { continue }
      $resolved = ($out | Select-Object -First 1).ToString().Trim()
      if ($resolved -and (Test-Path -LiteralPath $resolved) -and ($resolved -notlike "*\Microsoft\WindowsApps\*")) {
        return $resolved
      }
    } catch {
      continue
    }
  }
  return $null
}

$PythonExe = Resolve-RealPython
if (-not $PythonExe) {
  Write-Host "Erro: Python 3.9+ não encontrado." -ForegroundColor Red
  Write-Host "Instale com: winget install Python.Python.3.12"
  Write-Host "Ou baixe em: https://www.python.org/downloads/windows/"
  exit 1
}

# Encerra instâncias antigas do host nativo, se houver
try {
  Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like '*\.droptape\droptape_host.py*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
} catch {
  # ignora se WMI/CIM não estiver disponível
}

$installerArgs = @($InstallerPath, "install", "--python-bin", $PythonExe)
if ($ExtensionId) {
  $installerArgs += @("--extension-id", $ExtensionId)
}

& $PythonExe @installerArgs
exit $LASTEXITCODE
