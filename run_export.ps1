param(
    [Parameter(Mandatory = $true)]
    [string]$AccountDb,

    [string]$OutRaw20 = "$PSScriptRoot\exports\tron_accounts.raw20.bin",

    [long]$Limit = 0
)

$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$src = Join-Path $root "src\main\java\ExportTronAccounts.java"
$build = Join-Path $root "build"
$jar = Join-Path $root "lib\rocksdbjni.jar"

if (!(Test-Path -LiteralPath $jar)) {
    & (Join-Path $root "scripts\prepare_rocksdb.ps1")
}

New-Item -ItemType Directory -Force -Path $build | Out-Null
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $OutRaw20) | Out-Null

Write-Host "Compiling Java exporter..."
javac -encoding UTF-8 -cp $jar -d $build $src

Write-Host "Exporting account addresses..."
if ($Limit -gt 0) {
    java -Xmx4g -cp "$jar;$build" ExportTronAccounts $AccountDb $OutRaw20 $Limit
} else {
    java -Xmx4g -cp "$jar;$build" ExportTronAccounts $AccountDb $OutRaw20
}

Write-Host "Verifying raw20 output..."
python (Join-Path $root "scripts\verify_raw20.py") --raw $OutRaw20
