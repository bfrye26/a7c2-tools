# Build the per-user Windows installer from an existing PyInstaller bundle.
# Example:
#   powershell -File dev/desktop/build_windows_installer.ps1 `
#     -AppDir dist/A7C2Tools -OutFile dist/A7C2Tools-English-3.11-setup.exe `
#     -Makensis C:\tools\nsis\makensis.exe
param(
    [string]$AppDir = (Join-Path $PSScriptRoot '..\..\dist\A7C2Tools'),
    [string]$OutFile = (Join-Path $PSScriptRoot '..\..\dist\A7C2Tools-English-3.11-setup.exe'),
    [string]$Makensis = 'makensis.exe'
)

$AppDir = [IO.Path]::GetFullPath($AppDir)
$OutFile = [IO.Path]::GetFullPath($OutFile)
if (-not (Test-Path (Join-Path $AppDir 'A7C2Tools.exe'))) {
    throw "App bundle not found: $AppDir"
}
if (-not (Test-Path (Join-Path $AppDir 'LICENSE'))) {
    throw "App bundle has no LICENSE: $AppDir"
}
& $Makensis "/DAPP_DIR=$AppDir" "/DOUT_FILE=$OutFile" (Join-Path $PSScriptRoot 'windows-installer.nsi')
if ($LASTEXITCODE -ne 0) {
    throw "makensis failed with exit code $LASTEXITCODE"
}
Write-Output $OutFile
