#!/usr/bin/env bash
# Build the standalone BLE HID receiver independently of the ZMK workspace.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
firmware="$root/firmware/universal-dongle"
# shellcheck source=../firmware/universal-dongle/upstream.env
source "$firmware/upstream.env"
artifact_dir="$root/build/artifacts"
artifact="$artifact_dir/universal-dongle-supermini-reset-pairing.uf2"

usage() {
    cat <<'HELP'
Usage: scripts/universal-dongle.sh [--source]
Build the patched nRF52840 SuperMini receiver from pinned upstream source.
Run on a host with Podman or Docker (not inside the ZMK container).
  --source        Alias for the default source build.
  -h, --help      Show this help.
Output: build/artifacts/universal-dongle-supermini-reset-pairing.uf2
HELP
}

if (( $# > 0 )); then
    case "$1" in
        --source) ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
    shift
fi
if (( $# != 0 )); then
    usage >&2
    exit 2
fi

engine="${DONGLE_CONTAINER_ENGINE:-}"
if [[ -z "$engine" ]]; then
    if command -v podman >/dev/null 2>&1; then
        engine=podman
    else
        engine=docker
    fi
fi
if [[ "$engine" != podman && "$engine" != docker ]] || ! command -v "$engine" >/dev/null 2>&1; then
    echo "Source build requires Podman or Docker on the host." >&2
    exit 1
fi

# Keep NCS and its Zephyr version isolated from the existing ZMK toolchain.
src="$root/build/universal-dongle/source"
patch="$firmware/patches/0001-reset-button-pairing.patch"
header="$src/firmware-bluetooth/src/pairing_window.h"
mkdir -p "$artifact_dir"
tmp="$(mktemp "$artifact_dir/.universal-dongle.XXXXXXXX")"
patched=false
cleanup() {
    rm -f "$tmp"
    if [[ "$patched" == true ]]; then
        rm -f "$header"
        git -C "$src" apply --reverse "$patch"
    fi
}
trap cleanup EXIT

if [[ ! -d "$src/.git" ]]; then
    if [[ -e "$src" ]]; then
        echo "Incomplete source checkout: remove $src and retry." >&2
        exit 1
    fi
    mkdir -p "$(dirname "$src")"
    git init "$src"
    git -C "$src" remote add origin "$UPSTREAM_REPO.git"
    git -C "$src" fetch --depth=1 origin "$UPSTREAM_COMMIT"
    git -C "$src" checkout --detach FETCH_HEAD
fi
if [[ "$(git -C "$src" rev-parse HEAD)" != "$UPSTREAM_COMMIT" ]]; then
    echo "Unexpected source revision in $src; remove it and retry." >&2
    exit 1
fi
# Recover our own interrupted build, but never reset unrelated tracked edits.
if git -C "$src" apply --reverse --check "$patch" >/dev/null 2>&1; then
    git -C "$src" apply --reverse "$patch"
    rm -f "$header"
fi
if [[ -n "$(git -C "$src" status --porcelain --untracked-files=no)" || -e "$header" ]]; then
    echo "Unexpected changes in $src; remove the cache and retry." >&2
    exit 1
fi
git -C "$src" apply --check "$patch"
git -C "$src" apply "$patch"
patched=true
cp "$firmware/pairing_window.h" "$header"

mount="$src:/workdir/project"
container_args=()
if [[ "$engine" == podman ]]; then
    container_args+=(--userns=keep-id)
    mount+=:Z
fi
built="$src/firmware-bluetooth/artifacts/$UPSTREAM_ASSET"
rm -f "$built"
"$engine" run --rm "${container_args[@]}" -v "$mount" \
    -w /workdir/project/firmware-bluetooth "$UPSTREAM_BUILD_IMAGE" \
    ./build.sh nice_nano
cp "$built" "$tmp"
python3 "$firmware/verify_uf2.py" "$tmp"

# Publish only validated, custom-compiled images. Never substitute stock UF2.
chmod 644 "$tmp"
mv -f "$tmp" "$artifact"
printf 'Firmware ready: %s\n' "$artifact"
