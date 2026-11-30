#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo 'ANGLE MORT — WHITEBOX STUDIO V32'
command -v npm >/dev/null || { echo 'Installez Node.js 20+ / npm'; exit 1; }
command -v python3 >/dev/null || { echo 'Installez Python 3'; exit 1; }
if [[ ! -s vendor/three.module.js || ! -s vendor/examples/jsm/loaders/GLTFLoader.js ]]; then
  npm install
  npm run vendor:three
fi
echo 'Ouvrez http://127.0.0.1:8765'
python3 -m http.server 8765 --bind 127.0.0.1
