#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"

if [ ! -d "$DIR/venv" ]; then
    echo "Creating venv..."
    python3 -m venv "$DIR/venv"
    "$DIR/venv/bin/pip" install --quiet numpy psutil
fi

export PYTHONPATH="$DIR/machine:$PYTHONPATH"
"$DIR/venv/bin/python3" "$DIR/machine/main.py"
