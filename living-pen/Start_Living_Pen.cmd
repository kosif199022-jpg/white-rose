@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" scripts\start-studio.py
) else (
  echo Run the one-time setup first: py -3.12 scripts\install-living-pen.py
  exit /b 2
)
