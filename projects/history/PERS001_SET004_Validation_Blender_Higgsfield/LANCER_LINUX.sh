#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v blender >/dev/null || { echo 'Blender 4.x non trouve dans le PATH'; exit 1; }
blender -b -P SET004_V6_Cinema_Blender.py -- --render
python3 valider_rendus.py
