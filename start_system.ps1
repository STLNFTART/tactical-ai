# Start Symbolic Recursion Coherence system (API + Physics Gateway)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

$env:GATEWAY_URL = "http://localhost:3000"
$env:GATEWAY_TOKEN = "pilot-console-primary-jwt-fallback-x992z"
$env:INITIAL_AUTH_TOKEN = $env:GATEWAY_TOKEN
# Full UI mode (React dashboard). Set API_ONLY=1 for headless.

Write-Host "Starting Physics Gateway on :3000 (with admin dashboard) ..."
Start-Process pwsh -ArgumentList "-NoExit", "-Command", "Set-Location '$Root\gateway-src'; `$env:INITIAL_AUTH_TOKEN='$($env:GATEWAY_TOKEN)'; npx tsx server.ts" -WindowStyle Minimized

Start-Sleep -Seconds 3

Write-Host "Starting SRC API on :8080 ..."
Start-Process pwsh -ArgumentList "-NoExit", "-Command", "Set-Location '$Root'; `$env:GATEWAY_URL='http://localhost:3000'; `$env:GATEWAY_TOKEN='$($env:GATEWAY_TOKEN)'; python -m uvicorn symbolic_recursion.server:app --host 0.0.0.0 --port 8080" -WindowStyle Minimized

Start-Sleep -Seconds 4

Write-Host "Running integration test..."
Set-Location $Root
python scripts/full_integration_test.py
python scripts/wire_resources.py

Write-Host ""
Write-Host "System live:"
Write-Host "  SRC Dashboard:  http://localhost:8080/dashboard"
Write-Host "  Gateway UI:     http://localhost:3000"
Write-Host "  SRC API:        http://localhost:8080/health"
Write-Host "  Gateway API:    http://localhost:3000/v1/health"
Write-Host "  Resources:  $Root\config\resources.json"
Write-Host ""
Write-Host "Agent MCP (stdio):  python -m symbolic_recursion.mcp.server"
Write-Host "Full agent stack:   .\scripts\start_agent.ps1"