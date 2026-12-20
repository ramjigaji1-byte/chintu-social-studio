#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
python3 install_skills.py
exec python3 -m studio.dashboard --open-browser "$@"
