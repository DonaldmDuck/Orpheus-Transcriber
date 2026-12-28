@echo off
setlocal

set "ROOT=%~dp0"
set "PYTHON=%ROOT%.venv\Scripts\python.exe"
set "FRONTEND=%ROOT%frontend"

if not exist "%PYTHON%" (
    echo Python environment not found at .venv.
    echo Follow the setup instructions in README.md first.
    pause
    exit /b 1
)

if not exist "%FRONTEND%\node_modules" (
    echo Frontend dependencies not found.
    echo Run npm install in the frontend folder first.
    pause
    exit /b 1
)

"%PYTHON%" -c "import fastapi, transkun, mido, uvicorn, multipart" >nul 2>nul
if errorlevel 1 (
    echo Backend dependencies are missing from .venv.
    echo Follow the setup instructions in README.md first.
    pause
    exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
    echo npm was not found. Install Node.js, then try again.
    pause
    exit /b 1
)

start "Orpheus Backend" /D "%ROOT%" "%PYTHON%" -m uvicorn backend.app:app --reload
start "Orpheus Frontend" /D "%FRONTEND%" cmd.exe /k "npm.cmd run dev -- --host 127.0.0.1 --open"
