@echo off
setlocal
set ROOT_DIR=%~dp0

echo Starting ExportSaathi AI...

cd /d "%ROOT_DIR%backend"
if not exist ".venv" (
  python -m venv .venv
)
.venv\Scripts\pip install -q -r requirements.txt

cd /d "%ROOT_DIR%frontend"
if not exist "node_modules" (
  call npm install
)

start "ExportSaathi Backend" cmd /k "cd /d "%ROOT_DIR%backend" && .venv\Scripts\uvicorn app.main:app --host 127.0.0.1 --port 8000"
start "ExportSaathi Frontend" cmd /k "cd /d "%ROOT_DIR%frontend" && npm run dev"

echo Backend:  http://localhost:8000/docs
echo Frontend: http://localhost:3000
endlocal
