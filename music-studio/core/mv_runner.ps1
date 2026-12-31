param(
    [string]$Batch = 'batch-01',
    [string]$Themes = '18-01,1-01,4-01,17-01,6-04,11-01,12-01,13-01,19-01,20-01',
    [switch]$Force
)
$ErrorActionPreference = 'Stop'
$ms = Split-Path -Parent $PSScriptRoot
$py = 'C:\comfyui\venv\Scripts\python.exe'
$logDir = Join-Path $ms "batches\$Batch\logs"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$allLog = Join-Path $logDir 'mv_run.log'

foreach ($tid in ($Themes -split ',')) {
    $tid = $tid.Trim()
    if (-not $tid) { continue }
    $log = Join-Path $logDir "mv_$tid.log"
    $stamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    "[$stamp] START MV $tid" | Out-File -FilePath $allLog -Append -Encoding utf8
    $argsList = @("$ms\core\mv_worker.py", 'all', '--theme', $tid)
    if ($Force) { $argsList += '--force' }
    & $py @argsList 2>&1 | ForEach-Object { $_ } | Tee-Object -FilePath $log -Append | Out-Host
    $code = $LASTEXITCODE
    $qaFile = Join-Path $ms "themes\*\${tid}\mv\qa.json"
    $status = 'unknown'
    $q = Get-ChildItem -Path (Join-Path $ms 'themes') -Recurse -Filter 'qa.json' -ErrorAction SilentlyContinue |
        Where-Object { $_.Directory.Parent.Name -eq $tid -and $_.Directory.Name -eq 'mv' } | Select-Object -First 1
    if ($q) {
        $status = (Get-Content -LiteralPath $q.FullName -Raw -Encoding utf8 | ConvertFrom-Json).status
    }
    "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] END MV $tid exit=$code qa=$status" | Out-File -FilePath $allLog -Append -Encoding utf8
}