# Installs dist/tabliczka-setup.exe for the current account, installs it again
# over itself and starts the installed program; throws at the first thing wrong.
# It changes that account's installation and may create its profile, so it is
# meant for the throwaway runner of the release workflow.

$ErrorActionPreference = 'Stop'

$folder = "$env:LOCALAPPDATA\Programs\tabliczka"
$startMenuShortcut = "$([Environment]::GetFolderPath('Programs'))\tabliczka.lnk"
$desktopShortcut = "$([Environment]::GetFolderPath('Desktop'))\tabliczka.lnk"
$profilePath = "$env:APPDATA\tabliczka\profile.json"
$strayPath = "$folder\_internal\stray.txt"

function Install-Program([string[]] $options = @()) {
  $setup = Start-Process -FilePath dist\tabliczka-setup.exe -Wait -PassThru `
    -ArgumentList (@('/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART') + $options)
  if ($setup.ExitCode -ne 0) {
    throw "The installer failed with exit code $($setup.ExitCode)."
  }
}

Install-Program
$installed = @(
  "$folder\tabliczka.exe", "$folder\LICENSE.txt", "$folder\NOTICES.txt",
  $startMenuShortcut, $desktopShortcut
)
foreach ($path in $installed) {
  if (-not (Test-Path $path)) {
    throw "The installer did not create $path."
  }
}

# Install again over the first one, as an upgrade without the desktop icon.
Set-Content -Path $strayPath -Value 'left by an earlier version'
if (-not (Test-Path $profilePath)) {
  New-Item -ItemType Directory -Force (Split-Path $profilePath) | Out-Null
  Set-Content -Path $profilePath `
    -Value '{"name": "Ola", "operation_limits": {}, "question_count": null}'
}
$profileHash = (Get-FileHash $profilePath).Hash
Install-Program '/MERGETASKS=!desktopicon'
if (Test-Path $strayPath) {
  throw 'Installing again kept a file of the earlier version.'
}
if (Test-Path $desktopShortcut) {
  throw 'Installing again without the desktop icon kept it.'
}
if ((Get-FileHash $profilePath).Hash -ne $profileHash) {
  throw 'Installing again changed the saved profile.'
}

Start-Process -FilePath "$folder\tabliczka.exe"
Start-Sleep -Seconds 20
$windows = Get-Process -Name tabliczka -ErrorAction SilentlyContinue |
  Where-Object MainWindowTitle -eq 'Tabliczka'
Stop-Process -Name tabliczka -Force -ErrorAction SilentlyContinue
if (-not $windows) {
  throw 'The program did not show its window within 20 seconds.'
}
