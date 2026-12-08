#!/bin/sh
# Runs a command in the KiCad 9 container, in the current directory, as the current user.
# keep-id + HOME: without them KiCad can't write, and SaveBoard fails or is silently lost.
# Usage: kicad.sh python3 build_pcb.py build | kicad.sh kicad-cli pcb drc ...
exec podman run --rm --userns=keep-id -e HOME=/tmp -v "$PWD":/w:Z -w /w \
    -e TRACK_W -e CLEARANCE docker.io/kicad/kicad:9.0 "$@"
