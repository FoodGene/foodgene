@echo off
setlocal
set "PROJECT_ROOT=%~dp0"
if exist "%PROJECT_ROOT%.venv\Scripts\python.exe" (
    set "PYTHON=%PROJECT_ROOT%.venv\Scripts\python.exe"
) else (
    set "PYTHON=python"
)

start "FoodGene Backend" /D "%PROJECT_ROOT%" cmd /k ""%PYTHON%" -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000"
start "FoodGene Frontend" /D "%PROJECT_ROOT%frontend" cmd /k "npm run dev -- --host 127.0.0.1"

echo Backend: http://127.0.0.1:8000
echo API docs: http://127.0.0.1:8000/docs
echo Frontend: http://127.0.0.1:5173
