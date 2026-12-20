/*
 * Copyright (c) 2026 Rafael Romão
 * SPDX-License-Identifier: MIT
 *
 * Dilemma settings meant to be tuned by hand. See the README beside this file.
 */

#ifndef DILEMMA_CONFIG_H
#define DILEMMA_CONFIG_H

/*
 * Normal pointer speed relative to raw sensor movement. The base ratio
 * defaults to 2/1 (2x) and is independent of the acceleration step.
 */
#ifndef DILEMMA_POINTER_BASE_NUMERATOR
#define DILEMMA_POINTER_BASE_NUMERATOR 2
#endif
#ifndef DILEMMA_POINTER_BASE_DENOMINATOR
#define DILEMMA_POINTER_BASE_DENOMINATOR 1
#endif

/*
 * The base scaler follows up to two step scalers. Limit both base cells
 * to 4: a 4096-count intermediate times 4 (plus a remainder) fits int16_t.
 */
#if DILEMMA_POINTER_BASE_NUMERATOR < 1 || DILEMMA_POINTER_BASE_NUMERATOR > 4 || \
    DILEMMA_POINTER_BASE_DENOMINATOR < 1 || DILEMMA_POINTER_BASE_DENOMINATOR > 4 || \
    DILEMMA_POINTER_BASE_NUMERATOR < DILEMMA_POINTER_BASE_DENOMINATOR
#error "Dilemma pointer base must be a ratio from 1 to 4, with cells from 1 to 4"
#endif

/*
 * One additional pointer speed step, expressed as a rational number for
 * ZMK's integer devicetree cells. The default 2/1 is 2x:
 * one step = 2x, two steps = 4x, relative to the normal pointer.
 */
#ifndef DILEMMA_POINTER_STEP_NUMERATOR
#define DILEMMA_POINTER_STEP_NUMERATOR 2
#endif
#ifndef DILEMMA_POINTER_STEP_DENOMINATOR
#define DILEMMA_POINTER_STEP_DENOMINATOR 1
#endif

/*
 * Each scaler uses signed 16-bit intermediate arithmetic. Limit each cell
 * to 16 and the ratio to [1, 4]. Even at the maximum, a 256-count packet
 * is at most 1024 after one step and 4096 after two, and the subsequent
 * base scaling (up to 4x) remains safely within a signed 16-bit report.
 */
#if DILEMMA_POINTER_STEP_NUMERATOR < 1 || DILEMMA_POINTER_STEP_NUMERATOR > 16 || \
    DILEMMA_POINTER_STEP_DENOMINATOR < 1 || DILEMMA_POINTER_STEP_DENOMINATOR > 16 || \
    DILEMMA_POINTER_STEP_NUMERATOR < DILEMMA_POINTER_STEP_DENOMINATOR || \
    DILEMMA_POINTER_STEP_NUMERATOR > 4 * DILEMMA_POINTER_STEP_DENOMINATOR
#error "Dilemma pointer step must be a ratio from 1 to 4, with cells from 1 to 16"
#endif

/*
 * Direction of the trackpad's edge scrolling: 0 keeps the direction the sensor
 * reports, 1 reverses it. Set it to 1 if scrolling goes the wrong way.
 */
#ifndef DILEMMA_SCROLL_INVERT
#define DILEMMA_SCROLL_INVERT 0
#endif

#if DILEMMA_SCROLL_INVERT != 0 && DILEMMA_SCROLL_INVERT != 1
#error "DILEMMA_SCROLL_INVERT must be 0 or 1"
#endif

/* Layer groups by symbolic name. The highest active tier wins. */
#define DILEMMA_POINTER_ONE_STEP_LAYERS NAV NAV_CP SHORTS MEDIA NUM NUM_CP SYM SYM_CP
#define DILEMMA_POINTER_TWO_STEP_LAYERS TEXT FUN MACROS

#endif /* DILEMMA_CONFIG_H */
