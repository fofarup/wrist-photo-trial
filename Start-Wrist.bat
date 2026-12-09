@echo off
setlocal
cd /d "%~dp0"
set "VENV_PY=.venv\Scripts\python.exe"
if exist "%VENV_PY%" goto install
where.exe py >nul 2>nul
if not errorlevel 1 (
    py -3 -m venv .venv
) else (
    python -m venv .venv
)
if errorlevel 1 goto failed
:install
if exist ".venv\wrist-ready" goto run
echo Installing dependencies. Keep this window open.
"%VENV_PY%" -m pip install -r requirements.txt
if errorlevel 1 goto failed
type nul > ".venv\wrist-ready"
:run
"%VENV_PY%" -B wrist_web.py --port 0 --open-browser
if errorlevel 1 goto failed
exit /b 0
:failed
echo Startup failed. Check that 64-bit Python 3.12 to 3.14 is installed and internet is available.
echo See README.txt for setup instructions.
pause
exit /b 1
