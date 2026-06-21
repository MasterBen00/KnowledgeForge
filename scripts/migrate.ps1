Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Push-Location "$PSScriptRoot\..\KnowledgeForge-backend"
try {
  alembic upgrade head
}
finally {
  Pop-Location
}
