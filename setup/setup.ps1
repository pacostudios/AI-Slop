# One-click setup. Everything goes inside this folder. Nothing is installed in Windows.
param([switch]$Yes, [switch]$SkipVoice)
. "$PSScriptRoot\common.ps1"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$tmp = Join-Path $Root 'work\setup'
New-Item -ItemType Directory -Force $tmp, (Join-Path $Root 'videos') | Out-Null
$env:TEMP = $tmp; $env:TMP = $tmp; $env:PIP_NO_CACHE_DIR = '1'; $env:PIP_DISABLE_PIP_VERSION_CHECK = '1'; $env:PIP_CONFIG_FILE = 'nul'

Write-Host 'Checking this PC...'
$free = [math]::Round((New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Root))).AvailableFreeSpace / 1e9)
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
if (-not [Environment]::Is64BitOperatingSystem) { throw 'This needs 64-bit Windows.' }
$browser = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $browser) { throw 'Microsoft Edge or Google Chrome is needed. Install one, then run this again.' }
Write-Host "  RAM $ram GB, free space $free GB, browser found"
if ($free -lt 10 -and -not $SkipVoice) { throw 'At least 10 GB of free space is needed on this drive.' }

if (-not $Yes) {
    Write-Host ''
    Write-Host 'This downloads about 3.1 GB into this folder:'
    Write-Host '  - Python and its packages   0.71 GB  (python.org, pypi.org, pytorch.org)'
    Write-Host '  - Malayalam-capable voice   2.39 GB  (ZONOS3-Mini, huggingface.co)'
    if ((Read-Host 'Type Y to start') -ne 'Y') { return }
}

Write-Host ''
Write-Host '[1/4] Python' -ForegroundColor Cyan
if (-not (Test-Path -LiteralPath $Python)) {
    $zip = Join-Path $tmp 'python.zip'
    Get-VerifiedFile 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' $zip 11133606 '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $Root 'python') -Force
    $pth = Join-Path $Root 'python\python312._pth'
    [IO.File]::WriteAllText($pth, "python312.zip`r`n.`r`nLib\site-packages`r`nimport site`r`n")
}
Write-Host '[2/4] Python packages (0.7 GB, a few minutes)' -ForegroundColor Cyan
$wheel = Join-Path $tmp 'pip-26.3.1-py3-none-any.whl'
Get-VerifiedFile 'https://files.pythonhosted.org/packages/81/58/267b69da183283de67d6f1567dca30b7725f556a5a96451a096e426097e4/pip-26.3.1-py3-none-any.whl' $wheel 1951159 '5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb'
& $Python "$wheel/pip" install --no-warn-script-location --require-hashes -r (Join-Path $PSScriptRoot 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'The packages did not install. Check the internet connection and run setup again.' }

if (-not $SkipVoice) {
    Write-Host '[3/4] Voice model (2.4 GB)' -ForegroundColor Cyan
    foreach ($f in @((Get-Content -LiteralPath "$PSScriptRoot\voice-files.json" -Raw | ConvertFrom-Json) | ForEach-Object { $_ })) {
        Write-Host "  $($f.name)"
        Get-VerifiedFile $f.url (Join-Path $Root "models\ZONOS3-Mini-hf\$($f.name)") $f.size $f.sha256
    }
}
Write-Host '[4/4] Test' -ForegroundColor Cyan
$a = @((Join-Path $Root 'app\make_video.py'), '--selftest'); if ($SkipVoice) { $a += '--silent' }
& $Python @a
if ($LASTEXITCODE -ne 0) { throw 'The test failed. Send a screenshot of this window.' }
Remove-Item -LiteralPath $tmp -Recurse -Force
Write-Host ''
Write-Host 'READY. Next: double-click "2 - Make voice only" and listen to it.' -ForegroundColor Green
