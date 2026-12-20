#!/usr/bin/env bash
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null; then
  echo "Python fehlt. Bitte von https://www.python.org/downloads/ installieren."
  exit 1
fi
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt
python app.py
