#pragma once

// Romak-only key bindings and physical-position aliases.
// Shared layer structure, behavior code and combo masks stay in their owners.

// The 36 ZMK key positions (zmk/definitions/config.dtsi), resolved to Romak
// keycodes for QMK's combo_ref_from_layer().
//
//   LTP LTR LTM LTI LTC | RTC RTI RTM RTR RTP
//   LHP LHR LHM LHI LHC | RHC RHI RHM RHR RHP
//   LBP LBR LBM LBI LBC | RBC RBI RBM RBR RBP
//           L2  L1  L0  | R0  R1  R2
#define P_LTP KC_Q
#define P_LTR KC_B
#define P_LTM KC_M
#define P_LTI KC_G
#define P_LTC KC_K
#define P_RTC KC_X
#define P_RTI KC_L
#define P_RTM KC_O
#define P_RTR KC_U
#define P_RTP KC_SCLN

#define P_LHP LT_D
#define P_LHR HRM_N
#define P_LHM HRM_S
#define P_LHI HRM_T
#define P_LHC KC_W
#define P_RHC KC_Z
#define P_RHI HRM_R
#define P_RHM HRM_A
#define P_RHR HRM_E
#define P_RHP LT_I

#define P_LBP KC_Y
#define P_LBR HRM_F
#define P_LBM HRM_C
#define P_LBI HRM_P
#define P_LBC KC_V
#define P_RBC KC_J
#define P_RBI MAGIC_KEY
#define P_RBM TH(TH_COMMA)
#define P_RBR TH(TH_DOT)
#define P_RBP KC_SLSH

#define P_L2 MS_BTN2
#define P_L1 L1_KEY
#define P_L0 L0_KEY
#define P_R0 R0_KEY
#define P_R1 R1_KEY
#define P_R2 MS_BTN1

// Romak home-row and pinky bindings.
#define HRM_N LCTL_T(KC_N)
#define HRM_S LALT_T(KC_S)
#define HRM_T LSFT_T(KC_T)
#define HRM_F LSG_T(KC_F)
#define HRM_C LSG_T(KC_C)
#define HRM_P LGUI_T(KC_P)
#define HRM_R LSFT_T(KC_R)
#define HRM_A LALT_T(KC_A)
#define HRM_E LCTL_T(KC_E)
#define LT_D LT(_SHORTS, KC_D)
#define LT_I LT(_SHORTS, KC_I)

// --- ALPHA1 (OMARCHY) ---------------------------------------------------
#define ALPHA1_L1     KC_Q,        KC_B,         KC_M,           KC_G,           KC_K
#define ALPHA1_R1     KC_X,        KC_L,         KC_O,           KC_U,           KC_SCLN
#define ALPHA1_L2     LT_D,        HRM_N,        HRM_S,          HRM_T,          KC_W
#define ALPHA1_R2     KC_Z,        HRM_R,        HRM_A,          HRM_E,          LT_I
#define ALPHA1_L3     KC_Y,        HRM_F,        HRM_C,          HRM_P,          KC_V
#define ALPHA1_R3     KC_J,        MAGIC_KEY,    TH(TH_COMMA),   TH(TH_DOT),     KC_SLSH
#define ALPHA1_L4     MS_BTN2,     L1_KEY,       L0_KEY
#define ALPHA1_R4     R0_KEY,      R1_KEY,       MS_BTN1

// --- MEHS -----------------------------------------------------------------
#define MEHS_L1       XXXXXXX,     MEH(KC_B),    MEH(KC_M),      MEH(KC_G),      XXXXXXX
#define MEHS_R1       XXXXXXX,     MEH(KC_L),    MEH(KC_O),      MEH(KC_U),      XXXXXXX
#define MEHS_L2       MEH(KC_D),   MEH(KC_N),    MEH(KC_S),      MEH(KC_T),      XXXXXXX
#define MEHS_R2       XXXXXXX,     MEH(KC_R),    MEH(KC_A),      MEH(KC_E),      MEH(KC_I)
#define MEHS_L3       XXXXXXX,     MEH_MT(KC_F), MEH_MT(KC_C),   MEH_MT(KC_P),   XXXXXXX
#define MEHS_R3       XXXXXXX,     MEH_MT(KC_H), MEH_MT(KC_COMM),MEH_MT(KC_DOT), XXXXXXX
#define MEHS_L4       XXXXXXX,     LT_CP_NAV,    MEH_MT(KC_SPC)
#define MEHS_R4       MEH_MT(KC_ENT), LT_CP_MEDIA, XXXXXXX

// ALPHA1_CP is the same layout above MEHS; keep aliases, not a second map.
#define ALPHA1_CP_L1  ALPHA1_L1
#define ALPHA1_CP_R1  ALPHA1_R1
#define ALPHA1_CP_L2  ALPHA1_L2
#define ALPHA1_CP_R2  ALPHA1_R2
#define ALPHA1_CP_L3  ALPHA1_L3
#define ALPHA1_CP_R3  ALPHA1_R3
#define ALPHA1_CP_L4  ALPHA1_L4
#define ALPHA1_CP_R4  ALPHA1_R4

// --- ALPHA2 ---------------------------------------------------------------
#define ALPHA2_L1     XXXXXXX,     KC_Q,         MC_QU,          KC_K,           XXXXXXX
#define ALPHA2_R1     XXXXXXX,     AC_OCIR,      AC_OACU,        AC_UACU,        XXXXXXX
#define ALPHA2_L2     KC_Y,        KC_Z,         KC_X,           KC_W,           XXXXXXX
#define ALPHA2_R2     XXXXXXX,     AC_ATIL,      AC_AACU,        AC_EACU,        AC_IACU
#define ALPHA2_L3     XXXXXXX,     KC_J,         MC_CED,         MC_RMAGIC,      XXXXXXX
#define ALPHA2_R3     XXXXXXX,     AC_OTIL,      AC_ACIR,        AC_ECIR,        XXXXXXX
#define ALPHA2_L4     XXXXXXX,     MC_REPEAT,    KC_UNDS
#define ALPHA2_R4     KC_SPC,      MC_SQO,       XXXXXXX

// --- BASE ------------------------------------------------------------------
#define BASE_L1       ALPHA1_L1
#define BASE_R1       ALPHA1_R1
#define BASE_L2       KC_D,        HRM_N,        HRM_S,          HRM_T,          KC_W
#define BASE_R2       KC_Z,        HRM_R,        HRM_A,          HRM_E,          KC_I
#define BASE_L3       ALPHA1_L3
#define BASE_R3       ALPHA1_R3
#define BASE_L4       ALPHA1_L4
#define BASE_R4       ALPHA1_R4

// Letter chord outputs, named after the Romak letter on each mask so other
// layouts remap by physical position; masks, layers and order stay in combos.c.
#define LAYOUT_COMBO_SEMI_OUTPUT TH(TH_SEMI)
#define LAYOUT_COMBO_K_OUTPUT KC_K
#define LAYOUT_COMBO_W_OUTPUT HT_W
#define LAYOUT_COMBO_V_OUTPUT KC_V
#define LAYOUT_COMBO_Q_OUTPUT HT_Q
#define LAYOUT_COMBO_X_OUTPUT KC_X
#define LAYOUT_COMBO_Z_OUTPUT HT_Z
#define LAYOUT_COMBO_J_OUTPUT KC_J
#define LAYOUT_COMBO_Y_OUTPUT HT_Y
#define LAYOUT_MEHS_COMBO_K_OUTPUT MEH(KC_K)
#define LAYOUT_MEHS_COMBO_W_OUTPUT MEH(KC_W)
#define LAYOUT_MEHS_COMBO_V_OUTPUT MEH(KC_V)
#define LAYOUT_MEHS_COMBO_X_OUTPUT MEH(KC_X)
#define LAYOUT_MEHS_COMBO_Z_OUTPUT MEH(KC_Z)
#define LAYOUT_MEHS_COMBO_J_OUTPUT MEH(KC_J)
#define LAYOUT_MEHS_COMBO_Q_OUTPUT MEH(KC_Q)
#define LAYOUT_MEHS_COMBO_Y_OUTPUT MEH(KC_Y)

// The chord outputs whose hold is two modifiers (hold-preferred, taphold.c).
#define LAYOUT_HOLD_PREFERRED_CHORDS case HT_W: case HT_Q: case HT_Z: case HT_Y:

// Alternate repeat targets that differ by layout (features/adaptive.c).
#define LAYOUT_ALT_REPEAT_Y KC_D
#define LAYOUT_ALT_REPEAT_H MC_OTILES  // ões; Romak only

// clang-format off

// --- SYMBOLS --------------------------------------------------------------
#define SYM_L1        XXXXXXX,     MC_TILDE,     KC_HASH,        TH(TH_SQO),     XXXXXXX
#define SYM_R1        XXXXXXX,     TH(TH_PERC),  TH(TH_EQL),     TH(TH_COLON),   XXXXXXX
#define SYM_L2        KC_AT,       TH(TH_CARET_Z), KC_DLR,       TH(TH_DQO),     XXXXXXX
#define SYM_R2        XXXXXXX,     TH(TH_QMARK), TH(TH_MINUS),   TH(TH_PLUS),    LT_UNDER
#define SYM_L3        XXXXXXX,     TH(TH_LT),    TH(TH_GT),      TH(TH_BTI),     XXXXXXX
#define SYM_R3        XXXXXXX,     TH(TH_EXCL),  TH(TH_SLASH),   TH(TH_STAR),    XXXXXXX
#define SYM_L4        XXXXXXX,     _______,      HLT_NUMCP_SPC
#define SYM_R4        XXXXXXX,     _______,      XXXXXXX

// --- Ç EXTENSION (one-shot after ç) ----------------------------------------
#define CCEDIL_L1     XXXXX_5
#define CCEDIL_R1     XXXXXXX,     XXXXXXX,      _______,        _______,        XXXXXXX
#define CCEDIL_L2     XXXXXXX,     XXXXXXX,      XXXXXXX,        MC_AOTIL,       XXXXXXX
#define CCEDIL_R2     XXXXXXX,     AC_ATIL,      _______,        XXXXXXX,        XXXXXXX
#define CCEDIL_L3     XXXXXXX,     XXXXXXX,      XXXXXXX,        MC_OTILES,      XXXXXXX
#define CCEDIL_R3     XXXXXXX,     AC_OTIL,      _______,        _______,        XXXXXXX
#define CCEDIL_L4     XXXXXXX,     OSL_A2,       _______
#define CCEDIL_R4     _______,     _______,      XXXXXXX

// --- SYMBOLS (copy above NAV) ---------------------------------------------
#define SYM_CP_L1     SYM_L1
#define SYM_CP_R1     SYM_R1
#define SYM_CP_L2     SYM_L2
#define SYM_CP_R2     XXXXXXX,     TH(TH_QMARK), TH(TH_MINUS),   TH(TH_PLUS),    KC_UNDS
#define SYM_CP_L3     SYM_L3
#define SYM_CP_R3     SYM_R3
#define SYM_CP_L4     XXXXXXX,     _______,      KC_SPC
#define SYM_CP_R4     KC_SPC,      _______,      XXXXXXX

// clang-format on

// Layer-taps that stand in for a layer LT() cannot carry; none on Romak.
#define LAYOUT_HIGH_LAYER_CASES
