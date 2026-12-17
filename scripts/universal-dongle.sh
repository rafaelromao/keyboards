#!/usr/bin/env bash
# Consume the standalone Universal Dongle firmware at the pinned gitlink.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
module="modules/rafaelromao/universal-dongle"
cd "$root"

# Initialize only this module (not QMK, Zephyr, or any other large module).
# A tracked gitlink pins the source. Never force away local changes.
git submodule update --init --checkout -- "$module"
if [[ ! -x "$module/build.sh" ]]; then
    echo "Incomplete Universal Dongle submodule: $module" >&2
    exit 1
fi

# Preserve the existing cache and exact UF2 destination, including inside the
# normal ./init.sh container where modules/ is a separate persistent volume.
export UNIVERSAL_DONGLE_BUILD_DIR="$root/build/universal-dongle"
export UNIVERSAL_DONGLE_ARTIFACT_DIR="$root/build/artifacts"
exec "$module/build.sh" "$@"
