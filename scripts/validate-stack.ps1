Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

docker compose up --build -d postgres redis api worker web
try {
  docker compose exec -T api alembic upgrade head
  $health = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health"
  if ($health.status -ne "ok") {
    throw "API health check failed"
  }
  $ready = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/ready"
  if ($ready.status -ne "ok") {
    throw "API readiness check failed"
  }
  Invoke-WebRequest -Uri "http://localhost:5173" -UseBasicParsing | Out-Null
  docker compose exec -T api sh -lc "pip install -e '.[dev]' >/tmp/knowledgeforge-test-install.log && pytest"
  Push-Location "$PSScriptRoot\..\KnowledgeForge-web"
  try {
    pnpm build
    pnpm test:unit -- --run
    $env:CI = "1"
    pnpm test:e2e -- --project=chromium
  }
  finally {
    Pop-Location
  }
}
finally {
  docker compose ps
}
