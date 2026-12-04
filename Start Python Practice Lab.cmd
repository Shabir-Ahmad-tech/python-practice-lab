@echo off
setlocal
title Python Practice Lab
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -B server.py --open-browser
    goto finished
)

py -3 -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    py -3 -B server.py --open-browser
    goto finished
)

python -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    python -B server.py --open-browser
    goto finished
)

if exist "..\..\.venv\Scripts\python.exe" (
    "..\..\.venv\Scripts\python.exe" -B server.py --open-browser
    goto finished
)

echo Python 3.8 or newer is needed to start Python Practice Lab.
echo Install Python from https://www.python.org/downloads/ and try again.
pause
exit /b 1

:finished
if not errorlevel 1 exit /b 0
echo Python Practice Lab could not start. See the message above for details.
pause
exit /b 1
