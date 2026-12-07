$projectRoot = $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = "python"
}

Start-Process -FilePath "powershell.exe" `
    -WorkingDirectory $projectRoot `
    -ArgumentList @(
        "-NoExit",
        "-Command",
        "& '$python' -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000"
    )

Start-Process -FilePath "powershell.exe" `
    -WorkingDirectory (Join-Path $projectRoot "frontend") `
    -ArgumentList @("-NoExit", "-Command", "npm run dev -- --host 127.0.0.1")

Write-Host "Backend: http://127.0.0.1:8000"
Write-Host "API docs: http://127.0.0.1:8000/docs"
Write-Host "Frontend: http://127.0.0.1:5173"
