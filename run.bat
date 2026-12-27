@echo off
REM Double-click to start AgriEdge AI on Windows
cd /d "%~dp0"
if not exist .venv (
  echo Creating virtual environment ... first time only
  python -m venv .venv
  call .venv\Scripts\activate
  python -m pip install --upgrade pip
  pip install -r requirements.txt
) else (
  call .venv\Scripts\activate
)
python run.py
pause
