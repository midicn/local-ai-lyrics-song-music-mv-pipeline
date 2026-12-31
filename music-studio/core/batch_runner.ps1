param(
  [string]$Batch = "batch-01",
  [string]$Themes = "1-01,4-01,17-01,18-01,6-04,11-01,12-01,13-01,19-01,20-01",
  [switch]$Force
)
# batch_runner.ps1 — 顺序跑一个批次全部主题的 S2/S3/S4 音频生产
$ErrorActionPreference = "Continue"
$py = "C:\comfyui\venv\Scripts\python.exe"
$core = Split-Path -Parent $MyInvocation.MyCommand.Path
$ms = Split-Path -Parent $core
$logs = Join-Path $ms "batches\$Batch\logs"
New-Item -ItemType Directory -Path $logs -Force | Out-Null
$summary = Join-Path $logs "batch_audio_run.log"
foreach ($t in ($Themes -split ",")) {
  $t = $t.Trim()
  if (-not $t) { continue }
  $log = Join-Path $logs ("run_{0}.log" -f $t)
  $argsList = @((Join-Path $core "run_theme.py"), "--theme", $t)
  if ($Force) { $argsList += "--force" }
  "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] START $t" | Tee-Object -FilePath $summary -Append
  & $py @argsList *>&1 | Tee-Object -FilePath $log
  "[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] END $t exit=$LASTEXITCODE" | Tee-Object -FilePath $summary -Append
}
"[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] BATCH AUDIO RUNNER DONE" | Tee-Object -FilePath $summary -Append