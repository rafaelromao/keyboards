#!/usr/bin/env bash
# Package the standalone BLE HID receiver, independently of the ZMK workspace.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../firmware/universal-dongle/upstream.env
source "$root/firmware/universal-dongle/upstream.env"
artifact_dir="$root/build/artifacts"
artifact="$artifact_dir/universal-dongle-supermini.uf2"

usage() {
    cat <<'HELP'
Usage: scripts/universal-dongle.sh [--source]
  (no arguments)  Fetch the pinned upstream nice!nano UF2 and verify SHA-256.
  --source        Rebuild the pinned source with the upstream Zephyr/NCS
                  container (run on a host with Podman or Docker).
  -h, --help      Show this help.

Output: build/artifacts/universal-dongle-supermini.uf2
HELP
}

mode=download
if (( $# > 0 )); then
    case "$1" in
        --source) mode=source ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
    shift
fi
if (( $# != 0 )); then
    usage >&2
    exit 2
fi

mkdir -p "$artifact_dir"
tmp="$(mktemp "$artifact_dir/.universal-dongle.XXXXXXXX")"
trap 'rm -f "$tmp"' EXIT

if [[ "$mode" == download ]]; then
    curl --fail --location --silent --show-error --retry 3 \
        --proto '=https' --proto-redir '=https' \
        "$UPSTREAM_REPO/releases/download/$UPSTREAM_TAG/$UPSTREAM_ASSET" \
        --output "$tmp"
    python3 "$root/firmware/universal-dongle/verify_uf2.py" "$tmp" \
        --sha256 "$UPSTREAM_SHA256"
else
    # Keep NCS and its Zephyr version isolated from modules/ and the ZMK
    # container. The upstream build.sh pins the SDK version for nice_nano.
    if command -v podman >/dev/null 2>&1; then
        engine=podman
    elif command -v docker >/dev/null 2>&1; then
        engine=docker
    else
        echo "Source build requires Podman or Docker on the host." >&2
        exit 1
    fi
    src="$root/build/universal-dongle/source"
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
    if [[ "$(git -C "$src" rev-parse HEAD)" != "$UPSTREAM_COMMIT" ]] ||
       [[ -n "$(git -C "$src" status --porcelain --untracked-files=no)" ]]; then
        echo "Unexpected source revision or tracked changes in $src; remove it and retry." >&2
        exit 1
    fi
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
    # Source builds can differ byte-for-byte from the distributed artifact.
    python3 "$root/firmware/universal-dongle/verify_uf2.py" "$tmp"
fi

# Leave any previous known-good artifact untouched if a new build fails.
chmod 644 "$tmp"
mv -f "$tmp" "$artifact"
printf 'Firmware ready: %s\n' "$artifact"
