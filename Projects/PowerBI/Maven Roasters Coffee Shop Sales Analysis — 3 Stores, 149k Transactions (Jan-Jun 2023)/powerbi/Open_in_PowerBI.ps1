# Opens the Maven Roasters Power BI Template (.pbit) in Power BI Desktop.
# Once loaded, press Ctrl+S (File -> Save As) to save Maven_Roasters_Coffee_Shop_Sales.pbix.

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pbitPath = Join-Path $scriptDir "Maven_Roasters_Coffee_Shop_Sales.pbit"
$pbipPath = Join-Path $scriptDir "Maven_Roasters_Coffee_Shop_Sales.pbip"

$pbiExe = Get-Command "PBIDesktopStore.exe" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $pbiExe) {
    $fallback = "$env:ProgramFiles\Microsoft Power BI Desktop\bin\PBIDesktop.exe"
    if (Test-Path $fallback) { $pbiExe = $fallback }
}

Write-Host "Power BI Template: $pbitPath" -ForegroundColor Cyan
Write-Host "Power BI Project : $pbipPath" -ForegroundColor Cyan

if ($pbiExe) {
    Write-Host "Launching Power BI Desktop ($pbiExe)..." -ForegroundColor Green
    Start-Process -FilePath $pbiExe -ArgumentList "`"$pbitPath`""
    Write-Host "Tip: Confirm the SourceFilePath parameter points to Coffee Shop Sales.xlsx, click Load, then File -> Save As (.pbix)." -ForegroundColor Yellow
} else {
    Write-Warning "Power BI Desktop executable not found in PATH. Open $pbitPath manually."
}
