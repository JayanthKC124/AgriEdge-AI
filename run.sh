#!/usr/bin/env bash
# Start AgriEdge AI on Linux / macOS / Raspberry Pi
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Creating virtual environment (first time only)..."
  python3 -m venv .venv
  source .venv/bin/activate
  pip install --upgrade pip
  pip install -r requirements.txt
else
  source .venv/bin/activate
fi
python run.py "$@"
