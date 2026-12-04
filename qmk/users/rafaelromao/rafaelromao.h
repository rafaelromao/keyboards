#pragma once

#include QMK_KEYBOARD_H

#include "definitions/layers.h"
#include "definitions/keycodes.h"
#ifdef LAYOUT_CASTER
#    include "definitions/layouts/caster.h"
#else
#    include "definitions/layouts/romak.h"
#endif
#include "definitions/keymap_blocks.h"
