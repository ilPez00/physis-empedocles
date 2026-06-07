#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"

if [ ! -d "$DIR/venv" ]; then
    echo "Creating venv..."
    python3 -m venv "$DIR/venv"
    "$DIR/venv/bin/pip" install --quiet numpy psutil
fi

# Shared physis runtime (editable, sibling repo on the dev drive).
"$DIR/venv/bin/pip" install --quiet -e "$DIR/../physis-machine-template"

export PYTHONPATH="$DIR/machine:$PYTHONPATH"
"$DIR/venv/bin/python3" "$DIR/machine/main.py"
