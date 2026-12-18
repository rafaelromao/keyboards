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
 */
#define DILEMMA_NAV_POINTER_MULTIPLIER 10

/*
 * Layers with the faster pointer, by their names in zmk/definitions/config.dtsi:
 * navigation and its copy on the mouse layer, shortcuts, and media (mouse).
 * The speed-up is applied once, however many of them are active.
 */
#define DILEMMA_FAST_POINTER_LAYERS NAV NAV_CP SHORTS MEDIA

#endif /* DILEMMA_CONFIG_H */
