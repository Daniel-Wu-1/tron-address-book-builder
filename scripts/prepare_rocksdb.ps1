param(
    [string]$Version = "9.7.4",
    [string]$LibDir = "$PSScriptRoot\..\lib"
)

$ErrorActionPreference = "Stop"

$libPath = Resolve-Path -LiteralPath (New-Item -ItemType Directory -Force -Path $LibDir)
$jarPath = Join-Path $libPath "rocksdbjni.jar"

if (Test-Path -LiteralPath $jarPath) {
    Write-Host "rocksdbjni.jar already exists: $jarPath"
    exit 0
}

$url = "https://repo1.maven.org/maven2/org/rocksdb/rocksdbjni/$Version/rocksdbjni-$Version.jar"

Write-Host "Downloading RocksDB JNI..."
Write-Host "URL: $url"
Write-Host "OUT: $jarPath"
Invoke-WebRequest -Uri $url -OutFile $jarPath
Write-Host "OK: $jarPath"
