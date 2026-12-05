#pragma once

// Magic Caster key bindings and physical-position aliases (ZMK:
// zmk/definitions/layouts/caster.dtsi). Selected with -DLAYOUT_CASTER
// (scripts/qmk.sh --layout caster). Shared layer structure, behavior code and
// combo masks stay in their owners.
//
//   Alpha 1       g d l      p o u         Alpha 2      q qu x     ã ó ú
//              c s t r      n e a i                  y z w k     õ é á í
//                f m H*     b , .                      j ç V*     ô ê â
//
// H* defaults H and V after a vowel; V* defaults V and H after a vowel.

// The 36 ZMK key positions, resolved to Caster keycodes for QMK's
// combo_ref_from_layer(). Combos match by keycode, so every position a combo
// names must have a keycode of its own here. The right bottom pinky is the one
// key that would repeat the home-row I, so it carries a stand-in layer-tap
// (LT_I_BOT below).
//
//   LTP LTR LTM LTI LTC | RTC RTI RTM RTR RTP
//   LHP LHR LHM LHI LHC | RHC RHI RHM RHR RHP
//   LBP LBR LBM LBI LBC | RBC RBI RBM RBR RBP
//           L2  L1  L0  | R0  R1  R2
#define P_LTP KC_Q
#define P_LTR KC_G
#define P_LTM KC_D
#define P_LTI KC_L
#define P_LTC KC_K
#define P_RTC KC_X
#define P_RTI KC_P
#define P_RTM KC_O
#define P_RTR KC_U
#define P_RTP KC_SCLN

#define P_LHP LT_C
#define P_LHR HRM_S
#define P_LHM HRM_T
#define P_LHI HRM_R
#define P_LHC KC_W
#define P_RHC KC_Z
#define P_RHI HRM_N
#define P_RHM HRM_E
#define P_RHR HRM_A
#define P_RHP LT_I

#define P_LBP LT_C
#define P_LBR HRM_F
#define P_LBM HRM_M
#define P_LBI MAGIC_KEY
#define P_LBC KC_V
#define P_RBC KC_J
#define P_RBI LGUI_T(KC_B)
#define P_RBM TH(TH_COMMA)
#define P_RBR TH(TH_DOT)
#define P_RBP LT_I_BOT

#define P_L2 MS_BTN2
#define P_L1 L1_KEY
#define P_L0 L0_KEY
#define P_R0 R0_KEY
#define P_R1 R1_KEY
#define P_R2 MS_BTN1

// Caster home-row and pinky bindings.
#define HRM_S LCTL_T(KC_S)
#define HRM_T LALT_T(KC_T)
#define HRM_R LSFT_T(KC_R)
#define HRM_N LSFT_T(KC_N)
#define HRM_E LALT_T(KC_E)
#define HRM_A LCTL_T(KC_A)
#define HRM_F LSG_T(KC_F)
#define HRM_M LSG_T(KC_M)
#define LT_C  LT(_SHORTS, KC_C)
#define LT_I  LT(_SHORTS, KC_I)

// clang-format off

// --- ALPHA1 ---------------------------------------------------------------
#define ALPHA1_L1     KC_Q,        KC_G,         KC_D,           KC_L,           KC_K
#define ALPHA1_R1     KC_X,        KC_P,         KC_O,           KC_U,           KC_SCLN
#define ALPHA1_L2     LT_C,        HRM_S,        HRM_T,          HRM_R,          KC_W
#define ALPHA1_R2     KC_Z,        HRM_N,        HRM_E,          HRM_A,          LT_I
#define ALPHA1_L3     LT_C,        HRM_F,        HRM_M,          MAGIC_KEY,      KC_V
#define ALPHA1_R3     KC_J,        LGUI_T(KC_B), TH(TH_COMMA),   TH(TH_DOT),     LT_I_BOT
#define ALPHA1_L4     MS_BTN2,     L1_KEY,       L0_KEY
#define ALPHA1_R4     R0_KEY,      R1_KEY,       MS_BTN1

// Pinkies. The bottom-right I is a stand-in layer-tap: LT(0, I) types I like
// LT(_SHORTS, I), and taphold.c holds SHORTS for it (LAYOUT_HIGH_LAYER_CASES).
#define LT_I_BOT LT(0, KC_I)

// --- MEHS -----------------------------------------------------------------
#define MEHS_L1       XXXXXXX,     MEH(KC_G),    MEH(KC_D),      MEH(KC_L),      XXXXXXX
#define MEHS_R1       XXXXXXX,     MEH(KC_P),    MEH(KC_O),      MEH(KC_U),      XXXXXXX
#define MEHS_L2       MEH(KC_C),   MEH(KC_S),    MEH(KC_T),      MEH(KC_R),      XXXXXXX
#define MEHS_R2       XXXXXXX,     MEH(KC_N),    MEH(KC_E),      MEH(KC_A),      MEH(KC_I)
#define MEHS_L3       MEH(KC_C),   MEH_MT(KC_F), MEH_MT(KC_M),   MEH_MT(KC_H),   XXXXXXX
#define MEHS_R3       XXXXXXX,     MEH_MT(KC_B), MEH_MT(KC_COMM),MEH_MT(KC_DOT), MEH(KC_I)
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
// Thumbs: apostrophe, underscore, Space, literal repeat.
#define ALPHA2_L1     XXXXXXX,     KC_Q,         MC_QU,          KC_X,           XXXXXXX
#define ALPHA2_R1     XXXXXXX,     AC_ATIL,      AC_OACU,        AC_UACU,        XXXXXXX
#define ALPHA2_L2     KC_Y,        KC_Z,         KC_W,           KC_K,           XXXXXXX
#define ALPHA2_R2     XXXXXXX,     AC_OTIL,      AC_EACU,        AC_AACU,        AC_IACU
#define ALPHA2_L3     KC_Y,        KC_J,         MC_CED,         MC_RMAGIC,      XXXXXXX
#define ALPHA2_R3     XXXXXXX,     AC_OCIR,      AC_ECIR,        AC_ACIR,        AC_IACU
#define ALPHA2_L4     XXXXXXX,     MC_SQO,       KC_UNDS
#define ALPHA2_R4     KC_SPC,      MC_REPEAT,    XXXXXXX

// --- BASE ------------------------------------------------------------------
#define BASE_L1       ALPHA1_L1
#define BASE_R1       ALPHA1_R1
#define BASE_L2       KC_C,        HRM_S,        HRM_T,          HRM_R,          KC_W
#define BASE_R2       KC_Z,        HRM_N,        HRM_E,          HRM_A,          KC_I
#define BASE_L3       KC_C,        HRM_F,        HRM_M,          MAGIC_KEY,      KC_V
#define BASE_R3       KC_J,        LGUI_T(KC_B), TH(TH_COMMA),   TH(TH_DOT),     KC_I
#define BASE_L4       ALPHA1_L4
#define BASE_R4       ALPHA1_R4

// Letter chord outputs, named after the Romak letter on each mask (combos.c),
// so Caster remaps by physical position: D+L x, T+R j, M+H* v, P+O q, N+E k,
// B+, z, S+T w, E+A y.
#define LAYOUT_COMBO_K_OUTPUT KC_X
#define LAYOUT_COMBO_W_OUTPUT LSA_T(KC_J)
#define LAYOUT_COMBO_V_OUTPUT KC_V
#define LAYOUT_COMBO_Q_OUTPUT LCA_T(KC_W)
#define LAYOUT_COMBO_X_OUTPUT KC_Q
#define LAYOUT_COMBO_Z_OUTPUT LSA_T(KC_K)
#define LAYOUT_COMBO_J_OUTPUT KC_Z
#define LAYOUT_COMBO_Y_OUTPUT LCA_T(KC_Y)
#define LAYOUT_MEHS_COMBO_K_OUTPUT MEH(KC_X)
#define LAYOUT_MEHS_COMBO_W_OUTPUT MEH(KC_J)
#define LAYOUT_MEHS_COMBO_V_OUTPUT MEH(KC_V)
#define LAYOUT_MEHS_COMBO_X_OUTPUT MEH(KC_Q)
#define LAYOUT_MEHS_COMBO_Z_OUTPUT MEH(KC_K)
#define LAYOUT_MEHS_COMBO_J_OUTPUT MEH(KC_Z)
#define LAYOUT_MEHS_COMBO_Q_OUTPUT MEH(KC_W)
#define LAYOUT_MEHS_COMBO_Y_OUTPUT MEH(KC_Y)
// Comma+dot: ; (Shift: :), hold appends it at the end of the line.
#define LAYOUT_COMBO_SEMI_OUTPUT TH(TH_SEMI_COLON)

// The chord holds are two modifiers: hold-preferred (taphold.c).
#define LAYOUT_HOLD_PREFERRED_CHORDS case LSA_T(KC_J): case LCA_T(KC_W): case LSA_T(KC_K): case LCA_T(KC_Y):

// Alternate repeat: Y types C; there is no H -> ões on Caster.
#define LAYOUT_ALT_REPEAT_Y KC_C

// Layer-taps whose layer LT() cannot carry (taphold.c high_layer).
#define LT_FUN_SCLN LT(FUN_STANDIN, KC_SCLN)  // lt FUN SEMICOLON
#ifdef RR_MACROS_ENABLE
#    define LT_COLON LT(MACROS_STANDIN, KC_SCLN)  // lt_colon_vim MACROS
#    define LAYOUT_HIGH_LAYER_COLON case LT_COLON: return _MACROS;
#else
#    define LT_COLON VIM_COLON
#    define LAYOUT_HIGH_LAYER_COLON
#endif
#define LAYOUT_HIGH_LAYER_CASES \
    case LT_I_BOT: return _SHORTS; \
    case LT_FUN_SCLN: return _FUN; \
    LAYOUT_HIGH_LAYER_COLON

// --- SYMBOLS ----------------------------------------------------------------
//        ~ # '       % = @
//     ;  ^ $ "       ? - + :
//        < > `       ! / *
// The left pinky types ; and holds Functions; the right pinky types the Vim
// colon and holds Macros; both bottom pinkies repeat them.
#define SYM_L1        XXXXXXX,     MC_TILDE,     KC_HASH,        TH(TH_SQO),     XXXXXXX
#define SYM_R1        XXXXXXX,     TH(TH_PERC),  TH(TH_EQL),     KC_AT,          XXXXXXX
#define SYM_L2        LT_FUN_SCLN, TH(TH_CARET_Z), KC_DLR,       TH(TH_DQO),     XXXXXXX
#define SYM_R2        XXXXXXX,     TH(TH_QMARK), TH(TH_MINUS),   TH(TH_PLUS),    LT_COLON
#define SYM_L3        LT_FUN_SCLN, TH(TH_LT),    TH(TH_GT),      TH(TH_BTI),     XXXXXXX
#define SYM_R3        XXXXXXX,     TH(TH_EXCL),  TH(TH_SLASH),   TH(TH_STAR),    LT_COLON
#define SYM_L4        XXXXXXX,     _______,      HLT_NUMCP_SPC
#define SYM_R4        XXXXXXX,     _______,      XXXXXXX

// --- SYMBOLS (copy above NAV): plain pinkies ---------------------------------
#define SYM_CP_L1     SYM_L1
#define SYM_CP_R1     SYM_R1
#define SYM_CP_L2     KC_SCLN,     TH(TH_CARET_Z), KC_DLR,       TH(TH_DQO),     XXXXXXX
#define SYM_CP_R2     XXXXXXX,     TH(TH_QMARK), TH(TH_MINUS),   TH(TH_PLUS),    VIM_COLON
#define SYM_CP_L3     KC_SCLN,     TH(TH_LT),    TH(TH_GT),      TH(TH_BTI),     XXXXXXX
#define SYM_CP_R3     XXXXXXX,     TH(TH_EXCL),  TH(TH_SLASH),   TH(TH_STAR),    VIM_COLON
#define SYM_CP_L4     XXXXXXX,     _______,      KC_SPC
#define SYM_CP_R4     KC_SPC,      _______,      XXXXXXX

// --- Ç EXTENSION (one-shot after ç): ã on the right index top, õ on its home
// row, as on Alpha 2; o u a , . fall through to Alpha 1; L1 reopens Alpha 2.
#define CCEDIL_L1     XXXXX_5
#define CCEDIL_R1     XXXXXXX,     AC_ATIL,     _______,        _______,        XXXXXXX
#define CCEDIL_L2     XXXXX_5
#define CCEDIL_R2     XXXXXXX,     AC_OTIL,     XXXXXXX,        _______,        XXXXXXX
#define CCEDIL_L3     XXXXX_5
#define CCEDIL_R3     XXXXXXX,     XXXXXXX,     _______,        _______,        XXXXXXX
#define CCEDIL_L4     XXXXXXX,     OSL_A2,       _______
#define CCEDIL_R4     _______,     _______,      XXXXXXX

// clang-format on
