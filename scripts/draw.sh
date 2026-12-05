#!/bin/bash
# Renders the diagrams: Magic Romak (default) into docs/img/diagrams, or with
# --layout caster the diagrams Magic Caster draws differently into
# docs/img/diagrams/caster. Run it in the toolchain container (yq, keymap, inkscape).
#
# Usage: draw [--layout <romak|caster>]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/layout.sh
source "$SCRIPT_DIR/layout.sh"

LAYOUT="romak"
while [ $# -gt 0 ]; do
    case "$1" in
    --layout | -l)
        LAYOUT="${2:-}"
        shift 2 || shift
        ;;
    --layout=*)
        LAYOUT="${1#*=}"
        shift
        ;;
    *)
        echo "Usage: draw [--layout <romak|caster>]" >&2
        exit 2
        ;;
    esac
done
layout_validate "$LAYOUT" || exit 2

DRAWER=docs/img/diagrams/keymap-drawer
SOURCE="$DRAWER/keymap-drawer.yaml"

# Create temporary directory
mkdir -p ./tmp

if [ "$LAYOUT" = "caster" ]; then
    # keymap-drawer-caster.yaml holds only what Caster draws differently: its
    # layers replace the Romak layers of the same name, its drop_combos name the
    # Romak combos ("p|layers") it does not draw, and its combos are added.
    # The result is a complete drawing, kept in tmp/ for tools that need one.
    OVERLAY="$DRAWER/keymap-drawer-caster.yaml"
    SOURCE="tmp/keymap-drawer-caster.yaml"
    cp "$DRAWER/keymap-drawer.yaml" "$SOURCE"
    yq -i ".layers += load(\"$OVERLAY\").layers | .combos |= map(select(([((.p | join(\",\")) + \"|\" + (.layers | join(\",\")))] - load(\"$OVERLAY\").drop_combos) | length == 1)) | .combos += load(\"$OVERLAY\").combos" "$SOURCE"
    export DIAGRAM_DIR="docs/img/diagrams/caster"
    mkdir -p "$DIAGRAM_DIR"
fi

# What does not change with the layout is drawn once, for Romak.
shared() { if [ "$LAYOUT" = "romak" ]; then "$@"; fi; }

# Separate target files
cp "$SOURCE" tmp/keymap-drawer.yaml
cp "$SOURCE" tmp/keymap-drawer-noseparatecombos.yaml
cp "$SOURCE" tmp/keymap-drawer-onlyseparatecombos.yaml

yq -i 'del(.combos[] | select(.draw_separate == true))' tmp/keymap-drawer-noseparatecombos.yaml
yq -i 'del(.combos[] | select(.draw_separate != true))' tmp/keymap-drawer-onlyseparatecombos.yaml

cp tmp/keymap-drawer-onlyseparatecombos.yaml tmp/keymap-drawer-onlyshortcutcombos.yaml
cp tmp/keymap-drawer-onlyseparatecombos.yaml tmp/keymap-drawer-onlynavcombos.yaml

yq -i 'del(.combos[] | select(.layers | contains(["shortcuts"]) | not))' tmp/keymap-drawer-onlyshortcutcombos.yaml
yq -i 'del(.combos[] | select(.layers | contains(["nav"]) | not))' tmp/keymap-drawer-onlynavcombos.yaml

# Generate SVG files using keymap

# "Usage: draw-image <input_file> <image_name> [--combos-only] [--2cols] [<layer1 layer2 layerN>]"

./scripts/draw-image.sh keymap-drawer.yaml all --2cols --footernote

shared ./scripts/draw-image.sh keymap-drawer-onlyshortcutcombos.yaml shortcutcombos --combos-only --2cols shortcuts
shared ./scripts/draw-image.sh keymap-drawer-onlynavcombos.yaml navcombos --combos-only --2cols nav

./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml overview --2cols --footernote alpha1 alpha2 ç-extension vim numbers symbols shortcuts mehs nav media text macros func toggles 
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml alphas alpha1 alpha2
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml cedil ç-extension
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml toggles toggles
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml shifted shifted1 shifted2
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml vim alpha1 vim

./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml alpha1 alpha1
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml numbers numbers
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml symbols symbols 
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml functions func
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml shortcuts shortcuts
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml mehs mehs 
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml nav nav 
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml text text 
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml media media 
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml macros macros 

./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml intellij intellij-meh intellij-hyper
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml vscode vscode-meh vscode-hyper
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml nvim nvim-meh
./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml mehs_excalidraw mehs_excalidraw
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml meh-morphs --2cols left-meh-morphs right-meh-morphs
shared ./scripts/draw-image.sh keymap-drawer-noseparatecombos.yaml window desktop-management window-management
