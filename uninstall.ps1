$ErrorActionPreference = "Stop"

try {
  Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like '*\.droptape\droptape_host.py*' } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
} catch {
  # ignora se WMI/CIM não estiver disponível
}

$removed = 0

$regKeys = @(
  "HKCU:\Software\Google\Chrome\NativeMessagingHosts\com.droptape.host",
  "HKCU:\Software\Chromium\NativeMessagingHosts\com.droptape.host",
  "HKCU:\Software\BraveSoftware\Brave-Browser\NativeMessagingHosts\com.droptape.host",
  "HKCU:\Software\Microsoft\Edge\NativeMessagingHosts\com.droptape.host"
)

foreach ($key in $regKeys) {
  if (Test-Path -LiteralPath $key) {
    Remove-Item -LiteralPath $key -Force
    Write-Host "✓ Removido: $key"
    $removed++
  }
}

$dropTapeDir = Join-Path $env:USERPROFILE ".droptape"
$filesToRemove = @(
  (Join-Path $dropTapeDir "droptape_host.py"),
  (Join-Path $dropTapeDir "droptape_host.bat"),
  (Join-Path $dropTapeDir "com.droptape.host.json")
)

foreach ($file in $filesToRemove) {
  if (Test-Path -LiteralPath $file) {
    Remove-Item -LiteralPath $file -Force
    Write-Host "✓ Removido: $file"
    $removed++
  }
}

if ((Test-Path -LiteralPath $dropTapeDir) -and -not (Get-ChildItem -LiteralPath $dropTapeDir -Force)) {
  Remove-Item -LiteralPath $dropTapeDir -Force
}

if ($removed -eq 0) {
  Write-Host "Nenhum manifesto do DropTape encontrado."
} else {
  Write-Host "Desinstalação concluída."
}
