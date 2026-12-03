#!/usr/bin/env sh
set -eu
studio_repo=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
studio_app="$studio_repo/apps/studio-local"
studio_workspace=${STUDIO_WORKSPACE:-"$studio_app/workspace-v55"}
if command -v python3 >/dev/null 2>&1; then studio_python=python3
elif command -v python >/dev/null 2>&1; then studio_python=python
else echo 'Python 3.10 minimum est requis.' >&2; exit 1
fi
"$studio_python" "$studio_app/scripts/prepare_v55_workspace.py" --workspace "$studio_workspace"
exec "$studio_python" "$studio_app/studio.py" serve --workspace "$studio_workspace" --open "$@"
