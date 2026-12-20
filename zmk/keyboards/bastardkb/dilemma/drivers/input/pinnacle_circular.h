/* SPDX-License-Identifier: MIT */
#ifndef PINNACLE_CIRCULAR_H
#define PINNACLE_CIRCULAR_H

#include <stdbool.h>
#include <stdint.h>

struct pinnacle_circular_config {
    uint16_t x_min, x_max, y_min, y_max;
    unsigned int rim_percent, steps_per_turn, pointer_divisor;
};

struct pinnacle_circular_state {
    bool touching, scrolling, angle_valid;
    int32_t x, y, angle;
    int32_t wheel_remainder, x_remainder, y_remainder;
};

struct pinnacle_circular_event {
    int32_t x, y, wheel;
};

/* Convert one absolute sample to the existing relative-mode event convention. */
struct pinnacle_circular_event pinnacle_circular_update(
    struct pinnacle_circular_state *state, const struct pinnacle_circular_config *config,
    uint16_t x, uint16_t y, uint8_t z);

#endif
