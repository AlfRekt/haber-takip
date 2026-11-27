@echo off
rem Scheduled collection wrapper for Windows Task Scheduler (M4.3).
rem Runs only due sources: python -m app.ingestion --due
rem Extra arguments are passed through (e.g. collect-due.cmd --help).
rem Output is appended to backend\ingest.log (ignored by Git via *.log).
setlocal
set "ROOT=%~dp0.."
set "PY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo [%date% %time%] ERROR: %PY% not found. Create the root .venv first. >> "%ROOT%\backend\ingest.log"
  exit /b 2
)
cd /d "%ROOT%\backend" || exit /b 2
set "PYTHONIOENCODING=utf-8"
echo ===== [%date% %time%] collect-due start >> ingest.log
"%PY%" -m app.ingestion --due %* >> ingest.log 2>&1
set "RC=%ERRORLEVEL%"
echo ===== [%date% %time%] collect-due exit %RC% >> ingest.log
exit /b %RC%
