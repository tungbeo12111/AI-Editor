@echo off
REM Modified by tungbeo12111 in 2026 for AI Editor (based on CapCap by notepower2k1, Apache-2.0).
setlocal
cd /d "%~dp0"

echo [AI Editor] Starting local client...
set "PATH=%~dp0bin\ffmpeg;%PATH%"
"%~dp0.venv\Scripts\python.exe" "%~dp0ui\gui.py"

if errorlevel 1 (
    echo.
    echo [AI Editor] Local client exited with an error.
    pause
)
