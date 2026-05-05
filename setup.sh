#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON=${PYTHON:-python3}

if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "ERROR: Python 3 is required but '$PYTHON' was not found."
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "Creating virtual environment in .venv"
  "$PYTHON" -m venv .venv
fi

echo "Activating virtual environment"
# shellcheck disable=SC1091
source .venv/bin/activate

echo "Upgrading pip"
python -m pip install --upgrade pip

echo "Installing Python dependencies from requirements.txt"
pip install -r requirements.txt

if python -c "import tkinter" >/dev/null 2>&1; then
  echo "tkinter is available"
else
  echo
  echo "WARNING: tkinter is not available in this Python environment."
  echo "On Linux, install it with your package manager before running the app."
  if command -v apt-get >/dev/null 2>&1; then
    echo "  sudo apt-get update && sudo apt-get install python3-tk"
  elif command -v dnf >/dev/null 2>&1; then
    echo "  sudo dnf install python3-tkinter"
  elif command -v pacman >/dev/null 2>&1; then
    echo "  sudo pacman -S tk"
  else
    echo "  Please install tkinter for your distribution."
  fi
fi

echo
if [ -f ".venv/bin/activate" ]; then
  echo "Setup complete. Activate the virtual environment with:"
  echo "  source .venv/bin/activate"
else
  echo "Setup complete."
fi
