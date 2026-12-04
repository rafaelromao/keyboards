#include <assert.h>
#include <stdio.h>
#include <string.h>

#include "rafaelromao.h"
#include "features/accents.h"
#include "features/adaptive.h"
#include "features/macros.h"
#include "features/select_word.h"
#include "features/shortcuts.h"
#include "features/smart.h"
#include "features/taphold.h"
#include "features/thumbs.h"
#include "features/vim.h"

bool process_custom(uint16_t keycode, bool pressed);

// ---------------------------------------------------------------------------
// The QMK seam: layers, modifiers, caps word and what was typed
// ---------------------------------------------------------------------------
static uint32_t layers;
static uint8_t  mods, oneshot_mods, caps_word;
static uint16_t typed[64];
static uint8_t  typed_mods[64];
static unsigned typed_count;
static uint8_t  seqs[16];
static unsigned seq_count;
static uint16_t now;

void layer_on(uint8_t layer) { layers |= 1UL << layer; }
void layer_off(uint8_t layer) { layers &= ~(1UL << layer); }
uint8_t layer_switch_get_layer(keypos_t key) { (void)key; return _ALPHA1; }
uint8_t get_mods(void) { return mods; }
void set_mods(uint8_t m) { mods = m; }
void del_mods(uint8_t m) { mods &= ~m; }
void register_mods(uint8_t m) { mods |= m; }
void unregister_mods(uint8_t m) { mods &= ~m; }
void add_weak_mods(uint8_t m) { (void)m; }
uint8_t get_oneshot_mods(void) { return oneshot_mods; }
void set_oneshot_mods(uint8_t m) { oneshot_mods = m; }
void clear_oneshot_mods(void) { oneshot_mods = 0; }
bool is_caps_word_on(void) { return caps_word; }
void caps_word_on(void) { caps_word = 1; }
void caps_word_off(void) { caps_word = 0; }
uint16_t timer_read(void) { return now; }
uint16_t timer_elapsed(uint16_t last) { return now - last; }
void tap_code(uint8_t keycode) { tap_code16(keycode); }
void tap_code16(uint16_t keycode) {
    assert(typed_count < 64);
    typed[typed_count]      = keycode;
    typed_mods[typed_count] = mods;
    ++typed_count;
}

// Features not under test
bool process_accents(uint16_t keycode, bool pressed) {
    // Accent keys are only recorded: their typing is features/accents.c's.
    if (keycode < AC_FIRST || keycode > MC_SQO) return false;
    if (pressed) tap_code16(keycode);
    return true;
}
bool process_shortcuts(uint16_t keycode, bool pressed) { (void)keycode; (void)pressed; return false; }
bool shortcuts_is_mac(void) { return false; }
bool process_macros(uint16_t keycode, bool pressed) { (void)keycode; (void)pressed; return false; }
bool process_select(uint16_t keycode, bool pressed) { (void)keycode; (void)pressed; return false; }
process_record_result_t process_thumbs(uint16_t keycode, keyrecord_t *record) { (void)keycode; (void)record; return PROCESS_RECORD_CONTINUE; }
void thumbs_magic(void) {}
void seq_play(uint8_t seq) { seqs[seq_count++] = seq; }

// macros.c's emitter, as it is
void execute_keycode(uint16_t keycode) {
    if (keycode >= SAFE_RANGE) {
        process_custom(keycode, true);
        process_custom(keycode, false);
    } else {
        tap_code16(keycode);
        adaptive_track(keycode);
    }
}

// ---------------------------------------------------------------------------
static void reset(void) {
    layers = 0;
    mods = oneshot_mods = caps_word = 0;
    typed_count = seq_count = 0;
    now += 5000;  // every adaptive rule has expired
    adaptive_clear();
    vim_off();
}

static keyrecord_t record(bool pressed, uint8_t taps) {
    keyrecord_t r = {.event.pressed = pressed, .tap.count = taps};
    return r;
}

static bool on(uint8_t layer) { return layers & (1UL << layer); }
static uint16_t last(void) { return typed[typed_count - 1]; }

// Press and release a key through the real tap-hold intercept; true when it
// handled the key (the firmware would not run the native action).
static bool press(uint16_t keycode, uint8_t taps) {
    keyrecord_t down = record(true, taps), up = record(false, taps);
    process_record_result_t a = process_taphold(keycode, &down);
    process_record_result_t b = process_taphold(keycode, &up);
    return a == PROCESS_RECORD_RETURN_FALSE && b == PROCESS_RECORD_RETURN_FALSE;
}

static void after(uint16_t key) {  // type a key the user just typed
    adaptive_track(key);
}

// ---------------------------------------------------------------------------
// Alternate repeat (both layouts)
// ---------------------------------------------------------------------------
static void alt_repeat_rules(void) {
    reset(); after(KC_A); adaptive_alt_repeat();
    assert(last() == KC_H);                                   // A -> H

    reset(); after(KC_Y); adaptive_alt_repeat();
#ifdef LAYOUT_CASTER
    assert(last() == KC_C);                                   // Y -> C (Caster)
#else
    assert(last() == KC_D);                                   // Y -> D (Romak)
#endif

    reset(); after(S(KC_I)); adaptive_alt_repeat();
    assert(seq_count == 1 && seqs[0] == SEQ_SQO);             // shifted I -> '

    reset(); after(KC_I); adaptive_alt_repeat();
    assert(last() == KC_I);                                   // i: literal repeat
    reset(); after(KC_I); adaptive_alt_repeat();

    const uint16_t to_alpha2[] = {KC_V, KC_X, KC_J};
    for (unsigned i = 0; i < 3; ++i) {
        reset(); after(to_alpha2[i]); adaptive_alt_repeat();
        assert(on(_ALPHA2) && typed_count == 0);               // V X J -> one-shot Alpha 2
    }

    reset(); after(KC_H); adaptive_alt_repeat();
#ifdef LAYOUT_CASTER
    assert(typed_count == 1 && last() == KC_H);                // H: literal repeat, no ões
#else
    assert(last() == MC_OTILES);                               // H -> ões (Romak)
#endif

    // Alpha 2 rules are the same on both layouts
    const uint16_t a2_in[]  = {KC_A, KC_E, KC_O, KC_I, KC_U};
    const uint16_t a2_out[] = {KC_X, KC_X, KC_X, KC_E, AC_ECIR};
    for (unsigned i = 0; i < 5; ++i) {
        reset(); after(a2_in[i]); adaptive_a2_alt_repeat();
        assert(last() == a2_out[i]);
    }

    // Caps word types the target shifted
    reset(); caps_word = 1; after(S(KC_A)); adaptive_alt_repeat();
    assert(last() == S(KC_H));
}

// The Alpha 2 thumbs: literal repeat and the reversed magic key
static void alpha2_keys(void) {
    reset(); after(KC_B);
    assert(process_custom(MC_REPEAT, true));
    assert(last() == KC_B);

    reset(); after(KC_B);
    assert(process_custom(MC_RMAGIC, true));
    assert(last() == KC_V);                                   // V*: V after a consonant

    reset(); after(KC_A);
    assert(process_custom(MC_RMAGIC, true));
    assert(last() == KC_H);                                   // H after a vowel

    reset(); caps_word = 1; after(KC_B);
    assert(process_custom(MC_RMAGIC, true));
    assert(last() == S(KC_V));
}

// ---------------------------------------------------------------------------
// Cancel
// ---------------------------------------------------------------------------
static void cancel_drops_the_layers_it_names(void) {
    reset();
    const uint8_t cleared[] = {_NUM, _NUM_CP, _ALPHA2, _CCEDIL, _NAV, _NAV_CP, _MEDIA, _FUN, _MEHS};
    for (unsigned i = 0; i < sizeof(cleared); ++i) layer_on(cleared[i]);
    layer_on(_VIM_NORMAL);
    caps_word = 1;
    smart_cancel();
    for (unsigned i = 0; i < sizeof(cleared); ++i) assert(!on(cleared[i]));
    assert(!on(_VIM_NORMAL) && !caps_word);
    assert(typed_count == 1 && typed[0] == KC_CNCL);
}

#ifdef LAYOUT_CASTER
// ---------------------------------------------------------------------------
// Caster pinkies and symbol holds
// ---------------------------------------------------------------------------
static void layer_tap_holds(uint16_t keycode, uint8_t layer) {
    keyrecord_t down = record(true, 0), up = record(false, 0);
    reset();
    assert(process_taphold(keycode, &down) == PROCESS_RECORD_RETURN_FALSE);
    assert(on(layer));
    assert(process_taphold(keycode, &up) == PROCESS_RECORD_RETURN_FALSE);
    assert(!on(layer));
}

static void symbol_and_pinky_holds(void) {
    layer_tap_holds(LT_FUN_SCLN, _FUN);   // ; pinky holds Functions
    layer_tap_holds(LT_COLON, _MACROS);   // : pinky holds Macros
    layer_tap_holds(LT_I_BOT, _SHORTS);   // the bottom-right I holds Shortcuts like the home-row I

    // Taps stay the native keys: ; and I
    reset();
    keyrecord_t tap = record(true, 1);
    assert(process_taphold(LT_FUN_SCLN, &tap) == PROCESS_RECORD_CONTINUE);
    assert(process_taphold(LT_I_BOT, &tap) == PROCESS_RECORD_CONTINUE);
    assert(typed_count == 0);
}

static void colon_pinky_taps_the_vim_aware_colon(void) {
    reset();
    assert(press(LT_COLON, 1));
    assert(last() == KC_COLN);                                // a plain colon outside vim

    // From the command layers the colon opens the command line, leaving NORMAL
    reset();
    assert(process_vim_kc(VIM_ON, true));
    assert(on(_VIM_NORMAL));
    assert(press(LT_COLON, 1));
    assert(last() == KC_COLN && !on(_VIM_NORMAL));

    reset();
    assert(process_vim_kc(VIM_ON, true));
    assert(process_vim_kc(VIM_COLON, true));                  // the typing copy's colon
    assert(last() == KC_COLN && !on(_VIM_NORMAL));
}

// comma+dot: th_semi_colon
static void comma_dot_semicolon(void) {
    reset();
    assert(press(TH(TH_SEMI_COLON), 1));
    assert(typed_count == 1 && last() == KC_SCLN && typed_mods[0] == 0);   // ;

    reset(); mods = MOD_MASK_SHIFT;
    assert(press(TH(TH_SEMI_COLON), 1));
    assert(last() == KC_SCLN && typed_mods[typed_count - 1] == MOD_MASK_SHIFT);  // Shift+tap: :

    reset();
    assert(press(TH(TH_SEMI_COLON), 0));
    assert(typed_count == 2 && typed[0] == KC_END && typed[1] == KC_SCLN);  // hold: end ;

    // Shift+hold: end, then :, and the Shift must not select to the end
    reset(); mods = MOD_MASK_SHIFT;
    assert(press(TH(TH_SEMI_COLON), 0));
    assert(typed[0] == KC_END && typed_mods[0] == 0);
    assert(typed[1] == KC_COLN || (typed[1] == KC_SCLN && typed_mods[1] == MOD_MASK_SHIFT));
    assert(mods == MOD_MASK_SHIFT);                                          // Shift is back

    reset(); oneshot_mods = MOD_MASK_SHIFT;
    assert(press(TH(TH_SEMI_COLON), 0));
    assert(typed[0] == KC_END && typed_mods[0] == 0 && typed[1] == KC_COLN);
    assert(oneshot_mods == 0);
}

// The chord holds are hold-preferred so the second key resolves the hold
extern bool get_hold_on_other_key_press(uint16_t keycode, keyrecord_t *record);
static void chord_holds_are_hold_preferred(void) {
    keyrecord_t r = record(true, 0);
    assert(get_hold_on_other_key_press(LSA_T(KC_J), &r));
    assert(get_hold_on_other_key_press(LCA_T(KC_W), &r));
    assert(get_hold_on_other_key_press(LSA_T(KC_K), &r));
    assert(get_hold_on_other_key_press(LCA_T(KC_Y), &r));
    assert(!get_hold_on_other_key_press(LSFT_T(KC_N), &r));  // home-row mods are tap-preferred
    assert(!get_hold_on_other_key_press(LT(_SHORTS, KC_C), &r));
}
#endif

int main(void) {
    alt_repeat_rules();
    alpha2_keys();
    cancel_drops_the_layers_it_names();
#ifdef LAYOUT_CASTER
    symbol_and_pinky_holds();
    colon_pinky_taps_the_vim_aware_colon();
    comma_dot_semicolon();
    chord_holds_are_hold_preferred();
    puts("PASS: Caster alternate repeat, Alpha 2 keys, symbol holds, comma+dot, cancel");
#else
    puts("PASS: Romak alternate repeat, Alpha 2 keys, cancel");
#endif
}
