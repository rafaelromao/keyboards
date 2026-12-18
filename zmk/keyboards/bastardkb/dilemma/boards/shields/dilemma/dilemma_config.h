/*
 * Copyright (c) 2026 Rafael Romão
 * SPDX-License-Identifier: MIT
 *
 * Dilemma settings meant to be tuned by hand. See the README beside this file.
 */

#ifndef DILEMMA_CONFIG_H
#define DILEMMA_CONFIG_H

/*
 * Pointer speed-up while a fast pointer layer is active, on top of the normal
 * trackpad speed. Scrolling and buttons are not affected.
 *
 * Change it here, or pass -DDTS_EXTRA_CPPFLAGS=-DDILEMMA_NAV_POINTER_MULTIPLIER=<n>
 * to a build (the build directory then keeps that value; see the README).
 */
#ifndef DILEMMA_NAV_POINTER_MULTIPLIER
#define DILEMMA_NAV_POINTER_MULTIPLIER 10
#endif

/*
 * ZMK's scaler works in 16 bits and supports parameters up to 16. Within that,
 * the largest trackpad packet (256 counts) times 16, times the 3/2 base speed,
 * is 6144: far from the 32767 a report can carry.
 */
#if DILEMMA_NAV_POINTER_MULTIPLIER < 1 || DILEMMA_NAV_POINTER_MULTIPLIER > 16
#error "DILEMMA_NAV_POINTER_MULTIPLIER must be between 1 and 16"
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

/*
 * Layers with the faster pointer, by their names in zmk/definitions/config.dtsi:
 * navigation and its copy on the mouse layer, shortcuts, and media (mouse).
 * The speed-up is applied once, however many of them are active.
 */
#define DILEMMA_FAST_POINTER_LAYERS NAV NAV_CP SHORTS MEDIA

#endif /* DILEMMA_CONFIG_H */
