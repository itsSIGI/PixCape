# PixCape Windows 10/11 One-Click PowerShell Installer
# Usage: powershell -ExecutionPolicy Bypass -File .\scripts\install-windows.ps1 -Mascot clawd
param(
    [Parameter(Mandatory = $false)]
    [string]$Mascot = "clawd"
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $PSScriptRoot
$ThemeSrc = Join-Path $RootDir "dist\windows\PixCape-$Mascot"

if (-not (Test-Path $ThemeSrc)) {
    Write-Host "Unknown theme '$Mascot'. Available themes in dist\windows:" -ForegroundColor Red
    Get-ChildItem (Join-Path $RootDir "dist\windows") | ForEach-Object { $_.Name -replace '^PixCape-', '' }
    exit 1
}

$DestDir = Join-Path $env:LOCALAPPDATA "Cursors\PixCape-$Mascot"
New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
Copy-Item -Path (Join-Path $ThemeSrc "*.ani"), (Join-Path $ThemeSrc "*.cur") -Destination $DestDir -Force

$RegKey = "HKCU:\Control Panel\Cursors"
$Map = @{
    "Arrow"       = "normal.ani"
    "Help"        = "help.ani"
    "AppStarting" = "working.ani"
    "Wait"        = "busy.ani"
    "Crosshair"   = "precision.ani"
    "IBeam"       = "text.ani"
    "NWPen"       = "handwriting.ani"
    "No"          = "unavailable.ani"
    "SizeNS"      = "vert.ani"
    "SizeWE"      = "horz.ani"
    "SizeNWSE"    = "dgn1.ani"
    "SizeNESW"    = "dgn2.ani"
    "SizeAll"     = "move.ani"
    "UpArrow"     = "alternate.ani"
    "Hand"        = "link.ani"
}

Set-ItemProperty -Path $RegKey -Name "(Default)" -Value "PixCape - $Mascot"
foreach ($entry in $Map.GetEnumerator()) {
    Set-ItemProperty -Path $RegKey -Name $entry.Key -Value (Join-Path $DestDir $entry.Value)
}

# Broadcast SPI_SETCURSORS (0x0057) so Windows refreshes immediately without logoff
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class NativeCursor {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@
[NativeCursor]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x01 -bor 0x02) | Out-Null
Write-Host "Applied PixCape ($Mascot) live on Windows!" -ForegroundColor Green
