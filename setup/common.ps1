# Shared helpers. Works in Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
$Root = Split-Path $PSScriptRoot -Parent
$Python = Join-Path $Root 'python\python.exe'

function Test-Download($Path, $Size, $Sha) {
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    if ((Get-Item -LiteralPath $Path).Length -ne $Size) { return $false }
    Write-Host '  Checking the file (this can take a minute)...'
    return ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -eq $Sha)
}

function Get-VerifiedFile($Url, $Path, $Size, $Sha) {
    if (Test-Download $Path $Size $Sha) { Write-Host '  Already here and correct.' -ForegroundColor Green; return }
    $part = "$Path.part"
    New-Item -ItemType Directory -Force (Split-Path $Path -Parent) | Out-Null
    $have = 0
    if (Test-Path -LiteralPath $part) { $have = (Get-Item -LiteralPath $part).Length }
    $free = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Path))).AvailableFreeSpace
    if ($free -lt ($Size - $have + 3GB)) { throw "Not enough free space for $(Split-Path $Path -Leaf)." }
    if ($have -lt $Size) {
        # -C - continues a download that was interrupted
        & curl.exe -L --fail --retry 5 --retry-delay 5 -C - -o $part $Url
        if ($LASTEXITCODE -ne 0) { throw 'Download stopped. Run this step again and it will continue where it left off.' }
    }
    if (-not (Test-Download $part $Size $Sha)) {
        Remove-Item -LiteralPath $part -Force
        throw 'The downloaded file is damaged and was removed. Run this step again.'
    }
    Move-Item -LiteralPath $part -Destination $Path -Force
    Write-Host '  Downloaded and verified.' -ForegroundColor Green
}
