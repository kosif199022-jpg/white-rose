@echo off
setlocal
cd /d "%~dp0"
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  py -3.12 scripts\install-living-pen.py
  if errorlevel 1 exit /b 1
  exit /b 0
)
python scripts\install-living-pen.py
exit /b %errorlevel%
