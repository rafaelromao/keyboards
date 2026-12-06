#include <assert.h>
#include <stdio.h>
#include <string.h>

#include "rafaelromao.h"

#define N(a) (sizeof(a) / sizeof((a)[0]))

// A layer is the 36 positions in block order: L1 R1 L2 R2 L3 R3 L4 R4.
#define LAYER36(name) {name##_L1, name##_R1, name##_L2, name##_R2, name##_L3, name##_R3, name##_L4, name##_R4}

static const uint16_t alpha1[] = LAYER36(ALPHA1);
#ifdef LAYOUT_CASTER
static const uint16_t base[]   = LAYER36(BASE);
static const uint16_t mehs[]   = LAYER36(MEHS);
static const uint16_t alpha2[] = LAYER36(ALPHA2);
static const uint16_t ccedil[] = LAYER36(CCEDIL);
static const uint16_t sym[]    = LAYER36(SYM);
static const uint16_t sym_cp[] = LAYER36(SYM_CP);
#endif

// The physical positions in the same order, as combos name them.
static const uint16_t positions[] = {
    P_LTP, P_LTR, P_LTM, P_LTI, P_LTC, P_RTC, P_RTI, P_RTM, P_RTR, P_RTP,
    P_LHP, P_LHR, P_LHM, P_LHI, P_LHC, P_RHC, P_RHI, P_RHM, P_RHR, P_RHP,
    P_LBP, P_LBR, P_LBM, P_LBI, P_LBC, P_RBC, P_RBI, P_RBM, P_RBR, P_RBP,
    P_L2,  P_L1,  P_L0,  P_R0,  P_R1,  P_R2,
};

// Positions in block order so one table can be compared to the other.
enum { LTP, LTR, LTM, LTI, LTC, RTC, RTI, RTM, RTR, RTP,
       LHP, LHR, LHM, LHI, LHC, RHC, RHI, RHM, RHR, RHP,
       LBP, LBR, LBM, LBI, LBC, RBC, RBI, RBM, RBR, RBP,
       L2, L1, L0, R0, R1, R2 };

#define EQ36(a, ...) do { const uint16_t e[36] = {__VA_ARGS__}; assert(sizeof(a) == sizeof(e)); for (unsigned i = 0; i < 36; ++i) { if ((a)[i] != e[i]) { printf("%s[%u]: %#x != %#x\n", #a, i, (a)[i], e[i]); assert(0); } } } while (0)

static void positions_follow_alpha1(void) {
    // combo_ref_from_layer() reads ALPHA1: every alias is that layer's key.
    // Block order is L1 R1 L2 R2 L3 R3 L4 R4 = the position order above.
    static_assert(N(alpha1) == 36 && N(positions) == 36, "36 positions");
    for (unsigned i = 0; i < 36; ++i) assert(alpha1[i] == positions[i]);
}

static void combo_positions_are_unique(void) {
    // Combos match by keycode, so two positions with one keycode would fire a
    // chord from either. The only repeats allowed are the left pinkies, which
    // no combo names.
    for (unsigned i = 0; i < 36; ++i) {
        for (unsigned j = i + 1; j < 36; ++j) {
            if (positions[i] != positions[j]) continue;
            #ifdef LAYOUT_CASTER
            assert(0 && "Caster positions must be unique");
#else
            assert(i == LHP && j == LBP);
#endif
        }
    }
}

#ifdef LAYOUT_CASTER
static void caster_tables(void) {
    EQ36(alpha1,
        KC_W, KC_G, KC_D, KC_L, KC_X, KC_Q, KC_P, KC_O, KC_U, KC_SCLN,
        LT(_SHORTS, KC_C), LCTL_T(KC_S), LALT_T(KC_T), LSFT_T(KC_R), KC_J, KC_K, LSFT_T(KC_N), LALT_T(KC_E), LCTL_T(KC_A), LT(_SHORTS, KC_I),
        KC_V, LSG_T(KC_F), LSG_T(KC_M), LGUI_T(ID_MAGIC), MC_SQO, KC_Z, LGUI_T(KC_B), TH(TH_COMMA), TH(TH_DOT), KC_Y,
        MS_BTN2, LT(_NAV, ID_REP), LT(_NUM, ID_SPC_NUM),  LT(_SYM, ID_A2), LT(_MEDIA, ID_SHIFT), MS_BTN1);
    EQ36(base,
        KC_W, KC_G, KC_D, KC_L, KC_X, KC_Q, KC_P, KC_O, KC_U, KC_SCLN,
        KC_C, LCTL_T(KC_S), LALT_T(KC_T), LSFT_T(KC_R), KC_J, KC_K, LSFT_T(KC_N), LALT_T(KC_E), LCTL_T(KC_A), KC_I,
        KC_V, LSG_T(KC_F), LSG_T(KC_M), LGUI_T(ID_MAGIC), MC_SQO, KC_Z, LGUI_T(KC_B), TH(TH_COMMA), TH(TH_DOT), KC_Y,
        MS_BTN2, LT(_NAV, ID_REP), LT(_NUM, ID_SPC_NUM),  LT(_SYM, ID_A2), LT(_MEDIA, ID_SHIFT), MS_BTN1);
    EQ36(mehs,
        MEH(KC_W), MEH(KC_G), MEH(KC_D), MEH(KC_L), MEH(KC_X), MEH(KC_Q), MEH(KC_P), MEH(KC_O), MEH(KC_U), XXXXXXX,
        MEH(KC_C), MEH(KC_S), MEH(KC_T), MEH(KC_R), MEH(KC_J), MEH(KC_K), MEH(KC_N), MEH(KC_E), MEH(KC_A), MEH(KC_I),
        MEH(KC_V), LGUI_T(KC_F), LGUI_T(KC_M), LGUI_T(KC_H), XXXXXXX, MEH(KC_Z), LGUI_T(KC_B), LGUI_T(KC_COMM), LGUI_T(KC_DOT), MEH(KC_Y),
        XXXXXXX, LT(_NAV, ID_ALPHA1_CP), LGUI_T(KC_SPC),  LGUI_T(KC_ENT), LT(_MEDIA, ID_ALPHA1_CP), XXXXXXX);
    EQ36(alpha2,
        XXXXXXX, KC_Q, MC_QU, KC_X, XXXXXXX,  XXXXXXX, AC_OTIL, AC_OACU, AC_UACU, XXXXXXX,
        KC_Y, KC_Z, KC_W, KC_K, XXXXXXX,  XXXXXXX, AC_ATIL, AC_EACU, AC_AACU, AC_IACU,
        KC_Y, KC_J, MC_CED, MC_RMAGIC, XXXXXXX,  XXXXXXX, AC_OCIR, AC_ECIR, AC_ACIR, AC_IACU,
        XXXXXXX, MC_SQO, KC_UNDS,  KC_SPC, MC_REPEAT, XXXXXXX);
    EQ36(ccedil,
        XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,  XXXXXXX, AC_OTIL, _______, _______, XXXXXXX,
        XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,  XXXXXXX, AC_ATIL, XXXXXXX, _______, XXXXXXX,
        XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,  XXXXXXX, XXXXXXX, _______, _______, XXXXXXX,
        XXXXXXX, OSL_A2, _______,  _______, _______, XXXXXXX);
    EQ36(sym,
        XXXXXXX, MC_TILDE, KC_HASH, TH(TH_SQO), XXXXXXX,  XXXXXXX, TH(TH_PERC), TH(TH_EQL), KC_AT, XXXXXXX,
        LT_FUN_SCLN, TH(TH_CARET_Z), KC_DLR, TH(TH_DQO), XXXXXXX,  XXXXXXX, TH(TH_QMARK), TH(TH_MINUS), TH(TH_PLUS), LT_COLON,
        LT_FUN_SCLN, TH(TH_LT), TH(TH_GT), TH(TH_BTI), XXXXXXX,  XXXXXXX, TH(TH_EXCL), TH(TH_SLASH), TH(TH_STAR), LT_COLON,
        XXXXXXX, _______, HLT_NUMCP_SPC,  XXXXXXX, _______, XXXXXXX);
    EQ36(sym_cp,
        XXXXXXX, MC_TILDE, KC_HASH, TH(TH_SQO), XXXXXXX,  XXXXXXX, TH(TH_PERC), TH(TH_EQL), KC_AT, XXXXXXX,
        KC_SCLN, TH(TH_CARET_Z), KC_DLR, TH(TH_DQO), XXXXXXX,  XXXXXXX, TH(TH_QMARK), TH(TH_MINUS), TH(TH_PLUS), VIM_COLON,
        KC_SCLN, TH(TH_LT), TH(TH_GT), TH(TH_BTI), XXXXXXX,  XXXXXXX, TH(TH_EXCL), TH(TH_SLASH), TH(TH_STAR), VIM_COLON,
        XXXXXXX, _______, KC_SPC,  KC_SPC, _______, XXXXXXX);

    // The eight letter chords, by the mask's Romak letter, and their holds.
    assert(LAYOUT_COMBO_K_OUTPUT == KC_X);
    assert(LAYOUT_COMBO_W_OUTPUT == LSA_T(KC_J));
    assert(LAYOUT_COMBO_V_OUTPUT == KC_V);
    assert(LAYOUT_COMBO_Q_OUTPUT == LCA_T(KC_W));
    assert(LAYOUT_COMBO_X_OUTPUT == KC_Q);
    assert(LAYOUT_COMBO_Z_OUTPUT == LSA_T(KC_K));
    assert(LAYOUT_COMBO_J_OUTPUT == KC_Z);
    assert(LAYOUT_COMBO_Y_OUTPUT == LCA_T(KC_Y));
    assert(LAYOUT_MEHS_COMBO_K_OUTPUT == MEH(KC_X));
    assert(LAYOUT_MEHS_COMBO_W_OUTPUT == MEH(KC_J));
    assert(LAYOUT_MEHS_COMBO_V_OUTPUT == MEH(KC_V));
    assert(LAYOUT_MEHS_COMBO_X_OUTPUT == MEH(KC_Q));
    assert(LAYOUT_MEHS_COMBO_Z_OUTPUT == MEH(KC_K));
    assert(LAYOUT_MEHS_COMBO_J_OUTPUT == MEH(KC_Z));
    assert(LAYOUT_MEHS_COMBO_Q_OUTPUT == MEH(KC_W));
    assert(LAYOUT_MEHS_COMBO_Y_OUTPUT == MEH(KC_Y));
    assert(LAYOUT_COMBO_SEMI_OUTPUT == TH(TH_SEMI_COLON));

    // The two-modifier chord holds are hold-preferred; the plain ones are not.
    const uint16_t holds[] = {LSA_T(KC_J), LCA_T(KC_W), LSA_T(KC_K), LCA_T(KC_Y)};
    for (unsigned i = 0; i < N(holds); ++i) {
        switch (holds[i]) {
            LAYOUT_HOLD_PREFERRED_CHORDS
            continue;
            default:
                assert(0);
        }
    }
    switch ((uint16_t)KC_X) {
        LAYOUT_HOLD_PREFERRED_CHORDS
        assert(0);
        default:
            break;
    }

    // Alt repeat: Y types C (not D), and Caster has no H -> ões
    assert(LAYOUT_ALT_REPEAT_Y == KC_C);
#ifdef LAYOUT_ALT_REPEAT_H
    assert(0);
#endif
}
#else
static void romak_tables(void) {
    assert(LAYOUT_COMBO_W_OUTPUT == LSA_T(KC_W));
    assert(LAYOUT_COMBO_SEMI_OUTPUT == TH(TH_SEMI));
    assert(LAYOUT_ALT_REPEAT_Y == KC_D);
    assert(LAYOUT_ALT_REPEAT_H == MC_OTILES);
    assert(P_RBP == KC_SLSH && P_RHP == LT(_SHORTS, KC_I));
}
#endif

int main(void) {
    positions_follow_alpha1();
    combo_positions_are_unique();
#ifdef LAYOUT_CASTER
    caster_tables();
    puts("PASS: Caster tables, positions, chords");
#else
    romak_tables();
    puts("PASS: Romak positions and chords");
#endif
}
