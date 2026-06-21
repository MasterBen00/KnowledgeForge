Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$outDir = Join-Path $PSScriptRoot "..\backups"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$target = Join-Path $outDir "knowledgeforge-$timestamp.dump"

docker compose exec -T postgres pg_dump -U knowledgeforge -d knowledgeforge -Fc | Set-Content -Encoding Byte -Path $target
Write-Host "Backup written to $target"
