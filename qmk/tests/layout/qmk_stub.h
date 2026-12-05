#pragma once

// Host-side QMK keycode seam for the layout tables: real HID values for the
// letters and symbols the tables use, QMK's own encodings for the modifier,
// layer-tap and mod-tap wrappers, and a distinct number for every other key.
#include <stdbool.h>
#include <stdint.h>

#define SAFE_RANGE 0x7E40
#define QK_MODS_MAX 0x1FFF
#define S(kc) (0x0200 | (kc))
#define LS(kc) S(kc)
#define MT(mod, kc) (0x2000 | ((mod) << 8) | (kc))
#define LCTL_T(kc) MT(0x01, (kc))
#define LSFT_T(kc) MT(0x02, (kc))
#define LALT_T(kc) MT(0x04, (kc))
#define LGUI_T(kc) MT(0x08, (kc))
#define LSG_T(kc) MT(0x0A, (kc))
#define LSA_T(kc) MT(0x06, (kc))
#define LCA_T(kc) MT(0x05, (kc))
#define MEH_T(kc) MT(0x07, (kc))
#define HYPR_T(kc) MT(0x0F, (kc))
#define LT(layer, kc) (0x4000 | (((layer) & 0x0F) << 8) | (kc))
#define MO(layer) (0x5220 | (layer))
#define TG(layer) (0x5300 | (layer))
#define MEH(kc) (0x0700 | (kc))
#define HYPR(kc) (0x0F00 | (kc))
#define C(kc) (0x0100 | (kc))
#define LALT(kc) (0x0400 | (kc))
#define RALT(kc) (0x1400 | (kc))
#define LSA(kc) (0x0600 | (kc))
#define LCA(kc) (0x0500 | (kc))
#define LSFT(kc) S(kc)
#define IS_QK_MOD_TAP(kc) (((kc) & 0xE000) == 0x2000)
#define IS_QK_LAYER_TAP(kc) (((kc) & 0xF000) == 0x4000)

enum {
    KC_NO = 0,
    KC_A = 4, KC_B, KC_C, KC_D, KC_E, KC_F, KC_G, KC_H, KC_I, KC_J, KC_K, KC_L, KC_M,
    KC_N, KC_O, KC_P, KC_Q, KC_R, KC_S, KC_T, KC_U, KC_V, KC_W, KC_X, KC_Y, KC_Z,
    KC_1, KC_2, KC_3, KC_4, KC_5, KC_6, KC_7, KC_8, KC_9, KC_0,
    KC_ENT, KC_ESC, KC_BSPC, KC_TAB, KC_SPC, KC_MINS, KC_EQL, KC_LBRC, KC_RBRC, KC_BSLS,
    KC_NUHS, KC_SCLN, KC_QUOT, KC_GRV, KC_COMM, KC_DOT, KC_SLSH, KC_CAPS,
    KC_F1, KC_F2, KC_F3, KC_F4, KC_F5, KC_F6, KC_F7, KC_F8, KC_F9, KC_F10, KC_F11, KC_F12,
    KC_F13, KC_F14, KC_F15, KC_F23 = 114, KC_F24,
    KC_INT1 = 0x87, KC_INT2, KC_INT3, KC_INT4, KC_INT5, KC_INT6, KC_INT7, KC_INT8, KC_INT9,
    KC_LNG1, KC_LNG2, KC_LNG3, KC_LNG4,
    KC_INS = 0x49, KC_HOME, KC_PGUP, KC_DEL, KC_END, KC_PGDN, KC_RGHT, KC_LEFT, KC_DOWN, KC_UP,
    KC_NUM = 0x53, KC_CNCL = 0x9B,
    KC_LCTL = 0xE0, KC_LSFT, KC_LALT, KC_LGUI,
    KC_COLN = S(KC_SCLN), KC_UNDS = S(KC_MINS), KC_DQUO = S(KC_QUOT), KC_QUES = S(KC_SLSH),
    KC_EXLM = S(KC_1), KC_AT = S(KC_2), KC_HASH = S(KC_3), KC_DLR = S(KC_4), KC_PERC = S(KC_5),
    KC_CIRC = S(KC_6), KC_AMPR = S(KC_7), KC_ASTR = S(KC_8), KC_LPRN = S(KC_9), KC_RPRN = S(KC_0),
    KC_TILD = S(KC_GRV), KC_PLUS = S(KC_EQL), KC_LCBR = S(KC_LBRC), KC_RCBR = S(KC_RBRC),
    KC_PIPE = S(KC_BSLS), KC_LT = S(KC_COMM), KC_GT = S(KC_DOT),
    // Keys the tables name that have no value here beyond being distinct.
    KC_OTHER_FIRST = 0x2800,
    KC_VOLU, KC_VOLD, KC_MUTE, KC_MPLY, KC_MPRV, KC_MNXT, KC_SLEP, KC_LBRC_SENTINEL,
    MS_BTN1 = 0x2900, MS_BTN2, MS_LEFT, MS_RGHT, MS_UP, MS_DOWN, MS_WHLU, MS_WHLD,
    QK_BOOT = 0x7C00,
    KC_KP_1 = 0x59
};

#define XXXXXXX KC_NO
#define _______ 0x0001
#define KC_TRNS _______
#define KC_LSG LSG_T
#define KC_LCA LCA_T
#define KC_KP_0 0x62
#define KC_RALT 0xE6
#define KC_RGUI 0xE7
#define KC_RCTL 0xE4
#define KC_RSFT 0xE5

// MT-less mod bits for hold assertions
#define MOD_BIT_CTRL 0x01
#define MOD_BIT_SHIFT 0x02
#define MOD_BIT_ALT 0x04
#define MOD_BIT_GUI 0x08
