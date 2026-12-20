/* SPDX-License-Identifier: MIT */
#include "pinnacle_circular.h"

#define RADIUS 1024
#define TURN 4096

/* The active rectangle maps to a unit circle. Clip out-of-range coordinates
 * before calculating the radius; its X/Y spans can differ on this ASIC.
 */
static int32_t normalize(uint16_t value, uint16_t low, uint16_t high)
{
    if (value < low) {
        value = low;
    } else if (value > high) {
        value = high;
    }
    return (int32_t)(value - low) * (2 * RADIUS) / (high - low) - RADIUS;
}

static int32_t magnitude(int32_t value)
{
    return value < 0 ? -value : value;
}

/* Monotonic octant interpolation, 4096 units per turn. The approximation
 * avoids floating point and gives exact axes/diagonals. Y increases downward
 * in absolute packets, so the angle increases clockwise.
 */
static int32_t angle_of(int32_t x, int32_t y)
{
    int32_t ax = magnitude(x), ay = magnitude(y);
    int32_t angle = ax >= ay ? ay * (TURN / 8) / ax :
                    TURN / 4 - ax * (TURN / 8) / ay;

    if (x < 0) {
        angle = TURN / 2 - angle;
    }
    if (y < 0) {
        angle = TURN - angle;
    }
    return angle % TURN;
}

static int32_t pointer_delta(int32_t delta, int32_t *remainder, unsigned int divisor)
{
    int32_t total = delta + *remainder;
    int32_t count = total / (int32_t)divisor;
    *remainder = total % (int32_t)divisor;

    /* Match the native relative packet range and keep existing ZMK scalers
     * within their signed-16-bit limits even on fast layers.
     */
    return count < -256 ? -256 : (count > 255 ? 255 : count);
}

struct pinnacle_circular_event pinnacle_circular_update(
    struct pinnacle_circular_state *state, const struct pinnacle_circular_config *config,
    uint16_t raw_x, uint16_t raw_y, uint8_t z)
{
    struct pinnacle_circular_event event = {0};

    if (!z || (!raw_x && !raw_y)) {
        *state = (struct pinnacle_circular_state){0};
        return event;
    }

    int32_t x = normalize(raw_x, config->x_min, config->x_max);
    int32_t y = normalize(raw_y, config->y_min, config->y_max);
    int32_t r2 = x * x + y * y;
    int32_t rim = RADIUS * (100 - config->rim_percent) / 100;
    bool angle_valid = r2 >= (RADIUS / 2) * (RADIUS / 2);

    /* The first sample chooses the mode for the entire contact, until lift.
     * Neither starting nor ending a contact generates movement or scroll.
     */
    if (!state->touching) {
        state->touching = true;
        state->scrolling = r2 >= rim * rim;
        state->x = x;
        state->y = y;
        state->angle_valid = angle_valid;
        if (angle_valid) {
            state->angle = angle_of(x, y);
        }
        return event;
    }

    if (state->scrolling) {
        if (angle_valid) {
            int32_t angle = angle_of(x, y);
            if (state->angle_valid) {
                int32_t delta = angle - state->angle;
                if (delta > TURN / 2) {
                    delta -= TURN;
                } else if (delta < -TURN / 2) {
                    delta += TURN;
                }
                /* A jump across more than a quarter turn between samples
                 * is ambiguous. Discard rather than emit a large scroll.
                 */
                if (magnitude(delta) <= TURN / 4) {
                    int32_t total = state->wheel_remainder -
                                    delta * (int32_t)config->steps_per_turn;
                    event.wheel = total / TURN;
                    state->wheel_remainder = total % TURN;
                } else {
                    state->wheel_remainder = 0;
                }
            }
            state->angle = angle;
        } else {
            /* Angle is unstable near the center: rebase on returning. */
            state->wheel_remainder = 0;
        }
        state->angle_valid = angle_valid;
    } else {
        event.x = pointer_delta(x - state->x, &state->x_remainder,
                                config->pointer_divisor);
        /* Absolute Y increases down; native relative Y increases up. */
        event.y = pointer_delta(state->y - y, &state->y_remainder,
                                config->pointer_divisor);
    }

    state->x = x;
    state->y = y;
    return event;
}
