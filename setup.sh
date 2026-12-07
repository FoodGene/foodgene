#!/bin/sh
set -eu

cd "$(dirname "$0")"

if ! command -v python3.11 >/dev/null 2>&1; then
    echo "Python 3.11 is required. Install it and rerun this script." >&2
    exit 1
fi

if [ ! -x .venv/bin/python ]; then
    python3.11 -m venv .venv
fi

.venv/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci

if [ ! -f .env ]; then
    cp .env.example .env
fi
if [ ! -f frontend/.env ]; then
    cp frontend/.env.example frontend/.env
fi

echo "Setup complete. Start backend and frontend using the commands in README.md."
