#pragma once

// Host-side QMK API seam for the real taphold, adaptive, smart and vim code on
// either layout: keycodes from the layout stub, a recording of what is typed,
// and the layer, modifier, caps-word and timer state those features read.
#include "../layout/qmk_stub.h"

#include <stddef.h>
#include <stdio.h>

#define PROGMEM
#define pgm_read_word(p) (*(p))
#define pgm_read_byte(p) (*(p))
#define pgm_read_dword(p) (*(p))

#define MOD_BIT(kc) (1U << ((kc) & 7))
#define MOD_MASK_CTRL 0x11
#define MOD_MASK_SHIFT 0x22
#define MOD_MASK_ALT 0x44
#define MOD_MASK_GUI 0x88
#define MOD_LSFT 0x02
#define QK_LSFT 0x0200
#define QK_RSFT 0x1200
#define QK_MODS_MAX_BEHAVIOR 0x1FFF
#define IS_MODIFIER_KEYCODE(kc) ((kc) >= 0xE0 && (kc) <= 0xE7)
#define IS_QK_MOMENTARY(kc) (((kc) & 0xFFE0) == 0x5220)
#define IS_QK_TOGGLE_LAYER(kc) (((kc) & 0xFFE0) == 0x5300)
#define IS_QK_ONE_SHOT_MOD(kc) (((kc) & 0xFFE0) == 0x52A0)
#define QK_MOD_TAP_GET_TAP_KEYCODE(kc) ((kc) & 0xFF)
#define QK_MOD_TAP_GET_MODS(kc) (((kc) >> 8) & 0x1F)
#define QK_LAYER_TAP_GET_TAP_KEYCODE(kc) ((kc) & 0xFF)
#define IS_COMBOEVENT(ev) ((ev).type == 1)
#define MOD_MASK_SHIFT_ONLY MOD_MASK_SHIFT
#define KC_RALT_UNUSED 0

typedef struct {
    uint8_t row, col;
} keypos_t;

typedef struct {
    keypos_t key;
    bool pressed;
    uint16_t time;
    uint8_t type;
} keyevent_t;

typedef struct {
    keyevent_t event;
    struct {
        uint8_t count;
    } tap;
} keyrecord_t;

typedef uint32_t layer_state_t;

void layer_on(uint8_t layer);
void layer_off(uint8_t layer);
uint8_t layer_switch_get_layer(keypos_t key);
uint8_t get_mods(void);
void set_mods(uint8_t mods);
void del_mods(uint8_t mods);
void register_mods(uint8_t mods);
void unregister_mods(uint8_t mods);
void add_weak_mods(uint8_t mods);
uint8_t get_oneshot_mods(void);
void set_oneshot_mods(uint8_t mods);
void clear_oneshot_mods(void);
bool is_caps_word_on(void);
void caps_word_on(void);
void caps_word_off(void);
uint16_t timer_read(void);
uint16_t timer_elapsed(uint16_t last);
void tap_code(uint8_t keycode);
void tap_code16(uint16_t keycode);
