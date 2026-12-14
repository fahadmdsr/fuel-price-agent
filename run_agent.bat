@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=python"
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else if exist "..\.venv\Scripts\python.exe" (
    set "PYTHON_EXE=..\.venv\Scripts\python.exe"
)

if "%~1"=="" (
    "%PYTHON_EXE%" fuel_agent.py
) else (
    "%PYTHON_EXE%" fuel_agent.py %*
)

echo.
pause
