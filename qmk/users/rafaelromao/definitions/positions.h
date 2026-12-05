#pragma once

// Compatibility include: the physical-position aliases live with the selected
// layout's keymap data.
#ifdef LAYOUT_CASTER
#    include "layouts/caster.h"
#else
#    include "layouts/romak.h"
#endif
