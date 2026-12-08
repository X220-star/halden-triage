# Run once from the repo folder:  powershell -ExecutionPolicy Bypass -File .\setup_windows.ps1
param([string]$PackDir = "C:\Users\D\Documents\Certifications\IIT - Roorkee\Classes\M6 Prototyping, Deployment & consulting\halden_data_pack")
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
New-Item -ItemType Directory -Force -Path "$Root\data","$Root\results","$Root\gate","$Root\src" | Out-Null
foreach ($f in "halden_sample.csv","eval_pool.csv","drift_window.csv","build_report.json") {
  $src = Join-Path $PackDir $f
  if (Test-Path -LiteralPath $src) { Copy-Item -LiteralPath $src -Destination "$Root\data\$f" -Force; Write-Host "copied $f" }
  else { Write-Warning "Missing: $src" }
}
$mk = Join-Path $PackDir "make_eval40.py"
if (Test-Path -LiteralPath $mk) { Copy-Item -LiteralPath $mk -Destination "$Root\src\make_eval40.py" -Force }
if (-not (Test-Path "$Root\.venv")) { py -m venv "$Root\.venv" }
& "$Root\.venv\Scripts\python.exe" -m pip install -r "$Root\requirements.txt"
if (-not (Test-Path "$Root\.env")) { Copy-Item "$Root\.env.example" "$Root\.env"; Write-Host "Created .env: open it and paste YOUR keys." }
Write-Host "Done. Next: .\.venv\Scripts\python.exe -m jupyter notebook halden_triage.ipynb"
