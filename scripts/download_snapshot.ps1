param(
    [Parameter(Mandatory = $true)]
    [string]$SnapshotUrl,

    [Parameter(Mandatory = $true)]
    [string]$OutDir,

    [ValidateSet("Stream", "File")]
    [string]$Mode = "File",

    [string]$ArchiveName = "LiteFullNode_output-directory.tgz"
)

$ErrorActionPreference = "Stop"

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$archivePath = Join-Path $OutDir $ArchiveName

if ($Mode -eq "Stream") {
    Write-Host "Streaming download and extraction..."
    Write-Host "URL: $SnapshotUrl"
    Write-Host "OUT: $OutDir"
    curl.exe -L $SnapshotUrl | tar.exe -xz -C $OutDir
    exit $LASTEXITCODE
}

Write-Host "Downloading snapshot archive with resume support..."
Write-Host "URL: $SnapshotUrl"
Write-Host "OUT: $archivePath"
curl.exe -L -C - -o $archivePath $SnapshotUrl
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

Write-Host "Extracting archive..."
tar.exe -xzf $archivePath -C $OutDir
exit $LASTEXITCODE
