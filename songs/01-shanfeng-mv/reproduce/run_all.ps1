param(
    [string]$Steps = "all",
    [switch]$Force,
    [string]$Python = ""
)
# local-ai-lyrics-song-music-mv-pipeline · PowerShell runner
# Examples:
#   .\run_all.ps1                       # run 00 -> 09
#   .\run_all.ps1 -Steps "04,05"        # only keyframes + shots
#   .\run_all.ps1 -Steps "06,07,08,09"  # reuse included assets/audio + records; run from step 06
#   .\run_all.ps1 -Steps 09 -Force
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Python) {
    $candidates = @("python", "py", "C:\comfyui\venv\Scripts\python.exe")
    foreach ($c in $candidates) {
        $cmd = Get-Command $c -ErrorAction SilentlyContinue
        if ($cmd) { $Python = $cmd.Source; break }
        if (Test-Path -LiteralPath $c) { $Python = $c; break }
    }
}
if (-not $Python) { throw "Python not found. Pass -Python <path-to-python.exe>" }
Write-Host "Python: $Python"

$map = [ordered]@{
    "00" = "00_preflight.py"; "01" = "01_gen_song_yue2.py"; "02" = "02_check_song_asr.py"; "03" = "03_master_song.py"
    "04" = "04_gen_keyframes.py"; "05" = "05_gen_shots.py"; "06" = "06_build_base.py"; "07" = "07_composite_final.py"
    "08" = "08_make_deliverables.py"; "09" = "09_verify_final.py"
}
if ($Steps -eq "all") { $list = @($map.Keys) } else { $list = $Steps -split "[,\s]+" | Where-Object { $_ } }
foreach ($s in $list) {
    $key = $s.PadLeft(2, "0")
    if (-not $map.Contains($key)) { throw "Unknown step: $s (use 00..09 or all)" }
    $script = Join-Path $here $map[$key]
    Write-Host "`n===== STEP $key · $($map[$key]) =====" -ForegroundColor Yellow
    $argsList = @($script)
    if ($Force -and $key -in @("01", "04", "05")) { $argsList += "--force" }
    & $Python @argsList
    if ($LASTEXITCODE -ne 0) { throw "Step $key failed with exit code $LASTEXITCODE" }
}
Write-Host "`nAll requested steps finished." -ForegroundColor Green