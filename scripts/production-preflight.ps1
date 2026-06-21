param(
  [string]$BackendEnvFile = "KnowledgeForge-backend/.env.production"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$root = Resolve-Path "$PSScriptRoot\.."
$envPath = Join-Path $root $BackendEnvFile

if (-not (Test-Path -LiteralPath $envPath)) {
  throw "Production env file not found: $envPath"
}

docker run --rm `
  --env-file $envPath `
  -v "$root\KnowledgeForge-backend:/app" `
  -w /app `
  python:3.14-slim `
  sh -lc "python -m pip install --upgrade pip >/tmp/pip-upgrade.log && pip install -e . >/tmp/kf-install.log && python - <<'PY'
from app.core.config import settings

settings.validate_production()
print('Production configuration preflight passed.')
PY"
