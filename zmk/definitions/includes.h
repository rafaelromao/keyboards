#include <dt-bindings/zmk/hid_usage.h>
#include <dt-bindings/zmk/hid_usage_pages.h>
#include <dt-bindings/zmk/modifiers.h>
#include <dt-bindings/zmk/pointing.h>

#include "helpers.h"
#include "config.dtsi"
// Romak is the default layout. scripts/zmk.sh --layout caster passes
// -DLAYOUT_CASTER to the devicetree preprocessor (DTS_EXTRA_CPPFLAGS).
#ifdef LAYOUT_CASTER
#include "layouts/caster.dtsi"
#else
#include "layouts/romak.dtsi"
#endif

#include "../features/mouse.dtsi"
#include "../features/vim.dtsi"
#include "../features/hud.dtsi"
#include "../features/os.dtsi"

#include "../features/accents.dtsi"
#include "../features/shortcuts.dtsi"
#include "../features/select.dtsi"

#include "../features/sentence.dtsi"
#include "../features/smart.dtsi"
#include "../features/adaptive.dtsi"
#include "../features/symbols.dtsi"

#include "../features/combos.dtsi"
#include "../features/leader.dtsi"

#if __has_include("../secret.dtsi")
#include "../secret.dtsi"
#endif
