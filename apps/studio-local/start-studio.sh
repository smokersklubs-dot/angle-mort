#!/usr/bin/env sh
set -eu
studio_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
studio_workspace=${STUDIO_WORKSPACE:-"$studio_dir/workspace-local"}
if command -v python3 >/dev/null 2>&1; then
  studio_python=python3
elif command -v python >/dev/null 2>&1; then
  studio_python=python
else
  echo 'Python 3.10 ou plus récent est nécessaire. Voir README.md.' >&2
  exit 1
fi
"$studio_python" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else "Python 3.10 minimum")'
exec "$studio_python" "$studio_dir/studio.py" serve --workspace "$studio_workspace" --open "$@"
