#!/usr/bin/env bash
# Compile with NCS in the same build container as ZMK, with its own toolchain.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$root/firmware/universal-dongle/upstream.env"
app="$(cd "$1" && pwd)"
case "$(uname -m)" in
    x86_64|aarch64) ;;
    *) echo "Unsupported Linux build architecture: $(uname -m)" >&2; exit 1 ;;
esac
for cmd in git python3 wget ninja gperf cmake; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "Missing $cmd. Start the repository build container with ./init.sh." >&2
        exit 1
    fi
done

# Keep the existing image's Python 3.10 and Zephyr SDK 0.17.0 untouched.
# Install the newer tools only on the first universal-dongle build, in the
# repository's persistent build directory, not in the disposable container.
tools="$root/build/universal-dongle/toolchain/$(uname -m)"
bootstrap="$tools/uv-$DONGLE_UV_VERSION"
uv="$bootstrap/bin/uv"
venv="$tools/venv-$DONGLE_PYTHON_VERSION"
sdk="$tools/zephyr-sdk-$DONGLE_SDK_VERSION"
ncs="$app/sdk/ncs-$NCS_VERSION"
mkdir -p "$tools"

if [[ ! -x "$uv" ]]; then
    python3 -m pip install --disable-pip-version-check --upgrade --target "$bootstrap" "uv==$DONGLE_UV_VERSION"
fi
export UV_PYTHON_INSTALL_DIR="$tools/python"
export UV_CACHE_DIR="$tools/uv-cache"
# West scripts contain absolute interpreter paths; recreate a moved or
# incomplete environment rather than accidentally using the ZMK system west.
if [[ ! -x "$venv/bin/python" ]] || ! "$venv/bin/west" --version >/dev/null 2>&1; then
    "$uv" venv --clear --managed-python --python "$DONGLE_PYTHON_VERSION" "$venv"
    "$uv" pip install --python "$venv/bin/python" west==1.5.0 "cmake==$DONGLE_CMAKE_VERSION"
fi
export VIRTUAL_ENV="$venv"
export PATH="$venv/bin:$PATH"
unset ZEPHYR_BASE ZEPHYR_SDK_INSTALL_DIR ZEPHYR_TOOLCHAIN_VARIANT

# Prepare precisely the same NCS manifest as the pinned upstream build.sh.
# Unlike upstream's .west-only test, a completed update is required before
# reuse, so a failed first download can be retried.
if [[ ! -f "$ncs/.west/config" ]]; then
    mkdir -p "$ncs/manifest"
    cat > "$ncs/manifest/west.yml" <<MANIFEST
manifest:
  remotes:
    - name: ncs
      url-base: https://github.com/nrfconnect
  projects:
    - name: nrf
      remote: ncs
      repo-path: sdk-nrf
      revision: $NCS_VERSION
      import: true
MANIFEST
    west init -l "$ncs/manifest"
fi
if [[ ! -f "$ncs/.west/universal-dongle-ready" ]]; then
    (cd "$ncs" && west update -o=--depth=1 -n)
    touch "$ncs/.west/universal-dongle-ready"
fi

# Use the SDK's build requirements, not ZMK's older Python libraries, and
# do not install Zephyr's unrelated compliance/test/documentation packages.
requirements="$venv/.requirements-$UPSTREAM_COMMIT"
if [[ ! -f "$requirements" ]]; then
    "$uv" pip install --python "$venv/bin/python" \
        -r "$ncs/zephyr/scripts/requirements-base.txt" \
        -r "$ncs/nrf/scripts/requirements.txt"
    touch "$requirements"
fi

# The v1 SDK uses a different on-disk layout and compiler than ZMK's v0.17
# SDK. Let the pinned Zephyr west extension install ARM and host tools only.
# The explicit SDK path is scoped to this child process.
export ZEPHYR_SDK_INSTALL_DIR="$sdk"
export ZEPHYR_TOOLCHAIN_VARIANT=zephyr
compiler="$sdk/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc"
if [[ ! -f "$sdk/.universal-dongle-ready" ]]; then
    (cd "$ncs" && west sdk install --version "$DONGLE_SDK_VERSION" \
        --install-dir "$sdk" --gnu-toolchains arm-zephyr-eabi)
    "$compiler" --version
    touch "$sdk/.universal-dongle-ready"
fi

# Upstream always uses a pristine application build and prints the commands.
# Ensure inherited upstream path overrides cannot redirect its output.
unset SDK_PATH_PREFIX BUILD_PATH_PREFIX ARTIFACTS_PATH
cd "$app"
exec ./build.sh nice_nano
