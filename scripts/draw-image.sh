#!/bin/bash

# Check if the output parameter is provided
if [ -z "$1" ] || [ -z "$2" ]; then
    echo "Usage: draw-image <input_file> <image_name> [--combos-only] [--2cols] [--footernote] [<layer1 layer2 layerN>]"
    exit 1
fi

# Assign the input file parameter
input_file="tmp/$1"

# Where the png lands: docs/img/diagrams unless the caller (draw --layout) says otherwise
out_dir="${DIAGRAM_DIR:-docs/img/diagrams}"

# Assign the output image name
image_name="$2"

# Check if --combos-only is provided
combos_only=""
if [ "$3" == "--combos-only" ]; then
    combos_only="--combos-only"
    shift 1
fi

# Work on a copy: the yq edits below used to land in the tracked config file,
# so whatever the last image needed got committed.
config="tmp/keymap-drawer-config.yaml"
cp docs/img/diagrams/keymap-drawer/keymap-drawer-config.yaml "$config"

# Check if --2cols is provided
yq eval '.draw_config.n_columns = 1' -i $config
if [ "$3" == "--2cols" ]; then
    yq eval '.draw_config.n_columns = 2' -i $config
    shift 1
fi

# Check if footernote is requested
yq eval '.draw_config.footer_text = "" ' -i $config
if [ "$3" == "--footernote" ]; then
    yq eval '.draw_config.footer_text = "Created with keymap-drawer"' -i $config
    shift 1
fi

# Assign the source parameter if provided
source_param=""
if [ ! -z "$3" ]; then
    shift 2
    source_param="-s $*"
fi

# Execute the command
keymap -c $config draw $source_param $combos_only -o "tmp/$image_name.svg" "$input_file"
inkscape --export-type png --export-filename "$out_dir/$image_name.png" --export-dpi 300 --export-background=white "tmp/$image_name.svg"