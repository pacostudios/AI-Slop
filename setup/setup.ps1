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
# What an earlier run already downloaded does not need space again
$need = 25
$voiceDir = Join-Path $Root 'models\higgs-tts-3-4b'
if (Test-Path -LiteralPath $voiceDir) { $need -= [math]::Floor((Get-ChildItem -LiteralPath $voiceDir -File | Measure-Object Length -Sum).Sum / 1e9) }
if (Test-Path -LiteralPath (Join-Path $Root 'python\Lib\site-packages\torch\lib\torch_cuda.dll')) { $need -= 10 }
if ($free -lt $need -and -not $SkipVoice) { throw "At least $need GB of free space is needed on this drive." }
if (-not $SkipVoice) {  # only the voice needs the graphics card
    $smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if (-not $smi) { throw 'No NVIDIA driver found. Install the latest NVIDIA driver first.' }
    $gpu = @(& nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits)[0] -split ',\s*'
    Write-Host "  Graphics card: $($gpu[0]), $($gpu[1]) MB"
    if ([int]$gpu[1] -lt 11500) { throw 'The voice needs a graphics card with 12 GB of memory.' }
}

if (-not $Yes) {
    Write-Host ''
    Write-Host 'This downloads about 12.9 GB into this folder:'
    Write-Host '  - Python and its packages   3.6 GB  (python.org, pypi.org, pytorch.org)'
    Write-Host '  - Voice, Higgs TTS 3        9.3 GB  (Boson AI, huggingface.co)'
    Write-Host ''
    Write-Host 'Voice licence: free for your own videos, also when they earn money, if every post'
    Write-Host 'says: "This audio was created with Boson AI''s Higgs Audio". Copy a voice only with'
    Write-Host 'permission. Full terms: https://huggingface.co/bosonai/higgs-tts-3-4b/blob/main/LICENSE'
    Write-Host ''
    if ((Read-Host 'Type Y to accept these terms and start') -ne 'Y') { return }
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
Write-Host '[2/4] Python packages (3.6 GB)' -ForegroundColor Cyan
$wheel = Join-Path $tmp 'pip-26.3.1-py3-none-any.whl'
Get-VerifiedFile 'https://files.pythonhosted.org/packages/81/58/267b69da183283de67d6f1567dca30b7725f556a5a96451a096e426097e4/pip-26.3.1-py3-none-any.whl' $wheel 1951159 '5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb'
& $Python "$wheel/pip" install --no-warn-script-location --require-hashes -r (Join-Path $PSScriptRoot 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'The packages did not install. Check the internet connection and run setup again.' }

if (-not $SkipVoice) {
    Write-Host '[3/4] Voice model (9.3 GB, continues if it was interrupted)' -ForegroundColor Cyan
    foreach ($f in @((Get-Content -LiteralPath "$PSScriptRoot\voice-files.json" -Raw | ConvertFrom-Json) | ForEach-Object { $_ })) {
        Write-Host "  $($f.name)"
        Get-VerifiedFile $f.url (Join-Path $Root "models\higgs-tts-3-4b\$($f.name)") $f.size $f.sha256
    }
}
Write-Host '[4/4] Test' -ForegroundColor Cyan
$a = @((Join-Path $Root 'app\make_video.py'), '--selftest'); if ($SkipVoice) { $a += '--silent' }
& $Python @a
if ($LASTEXITCODE -ne 0) { throw 'The test failed. Send a screenshot of this window.' }
Remove-Item -LiteralPath $tmp -Recurse -Force
if (Test-Path -LiteralPath (Join-Path $Root 'models\ZONOS3-Mini-hf')) { Write-Host 'The old voice is not used any more. You can delete the folder models\ZONOS3-Mini-hf (2.4 GB).' }
Write-Host ''
Write-Host 'READY. Next: double-click "2 - Choose narrator" (only once), then "MAKE THIS VIDEO" in a story folder.' -ForegroundColor Green
