@echo off
rem Scheduled collection wrapper for Windows Task Scheduler (M4.3).
rem Runs only due sources: python -m app.ingestion --due
rem Then local AI analyses (M10.51): python -m app.tools.auto_analyze --apply
rem then prediction tracking once a day (M10.30): python -m app.tools.track_predictions
rem and the Congress price cache once a day (M10.31): python -m app.tools.fetch_congress_prices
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
rem M10.51: local Ollama analyses for new events (at most AUTO_ANALYSIS_MAX_PER_RUN; no-op unless AUTO_ANALYSIS_ENABLED=true);
rem runs after collection so the two never write at the same time; exit code does not change the task result.
"%PY%" -m app.tools.auto_analyze --apply >> ingest.log 2>&1
rem M10.30: prediction tracking, at most once per 20 hours (stamp file); its exit code does not change the task result.
"%PY%" -m app.tools.track_predictions --apply --no-backup --once-per-hours 20 --quiet >> ingest.log 2>&1
rem M10.31: Congress price cache (incremental), at most once per 20 hours; exit code does not change the task result.
"%PY%" -m app.tools.fetch_congress_prices --apply --no-backup --once-per-hours 20 >> ingest.log 2>&1
echo ===== [%date% %time%] collect-due exit %RC% >> ingest.log
exit /b %RC%
