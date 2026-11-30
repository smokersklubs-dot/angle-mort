#!/usr/bin/env sh
set -eu
studio_repo=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec sh "$studio_repo/apps/studio-local/start-studio.sh" "$@"
