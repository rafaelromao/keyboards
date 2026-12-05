#include <assert.h>
#include <stdio.h>

#include "rafaelromao.h"

static const uint16_t alpha1_l2[] = {ALPHA1_L2};
static const uint16_t alpha1_r2[] = {ALPHA1_R2};
static const uint16_t alpha1_l3[] = {ALPHA1_L3};
static const uint16_t base_l2[] = {BASE_L2};
static const uint16_t base_r2[] = {BASE_R2};
static const uint16_t base_l3[] = {BASE_L3};
static const uint16_t cp_l2[] = {ALPHA1_CP_L2};

static const uint16_t alpha1_r3[] = {ALPHA1_R3};
static const uint16_t base_r3[] = {BASE_R3};

int main(void) {
#ifdef LAYOUT_CASTER
    assert(alpha1_l2[1] == LCTL_T(KC_S));  // S Ctrl, T Alt, R Shift
    assert(alpha1_l2[2] == LALT_T(KC_T));
    assert(alpha1_l2[3] == LSFT_T(KC_R));
    assert(alpha1_r2[1] == LSFT_T(KC_N));  // N Shift, E Alt, A Ctrl
    assert(alpha1_r2[2] == LALT_T(KC_E));
    assert(alpha1_r2[3] == LCTL_T(KC_A));
    assert(alpha1_l3[1] == LSG_T(KC_F));
    assert(alpha1_l3[2] == LSG_T(KC_M));
    assert(alpha1_r3[1] == LGUI_T(KC_B));
    assert(base_l2[0] == KC_C && base_r2[4] == KC_I);  // BASE: plain pinkies
    assert(base_l3[0] == KC_C && base_r3[4] == KC_I);
    assert(alpha1_l2[0] == LT(_SHORTS, KC_C) && alpha1_r2[4] == LT(_SHORTS, KC_I));
    assert(base_l2[1] == alpha1_l2[1] && base_r2[3] == alpha1_r2[3]);  // mods stay
    assert(base_l3[1] == alpha1_l3[1] && base_l3[2] == alpha1_l3[2]);
#else
    assert(alpha1_l2[1] == LCTL_T(KC_N));
    assert(alpha1_r2[3] == LCTL_T(KC_E));
    assert(alpha1_l3[1] == LSG_T(KC_F));
    assert(alpha1_l3[2] == LSG_T(KC_C));
    assert(base_l2[1] == alpha1_l2[1]);  // N stays Ctrl
    assert(base_r2[3] == alpha1_r2[3]);  // E stays Ctrl
    assert(base_l3[1] == alpha1_l3[1]);  // F stays Shift+GUI
    assert(base_l3[2] == alpha1_l3[2]);  // C stays Shift+GUI
    (void)alpha1_r3; (void)base_r3;
#endif

    assert(cp_l2[1] == alpha1_l2[1]);  // ALPHA1_CP is the base layout
    assert(cp_l2[0] == alpha1_l2[0]);  // pinkies included (ZMK: LAYOUT_ALPHA1_ROW_*)

    puts("PASS: BASE reuses the base layout's N/E/F/C mod-taps");
}
