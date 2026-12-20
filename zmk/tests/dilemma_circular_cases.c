/* SPDX-License-Identifier: MIT */
#include <assert.h>
#include "pinnacle_circular.h"

static struct pinnacle_circular_config config = {
    .x_min = 128, .x_max = 1920, .y_min = 64, .y_max = 1472,
    .rim_percent = 10, .steps_per_turn = 24, .pointer_divisor = 4,
};
static struct pinnacle_circular_state state;

static void expect(unsigned int x, unsigned int y, unsigned int z,
                   int dx, int dy, int wheel)
{
    struct pinnacle_circular_event event = pinnacle_circular_update(&state, &config, x, y, z);
    assert(event.x == dx);
    assert(event.y == dy);
    assert(event.wheel == wheel);
}

static void lift(void)
{
    expect(0, 0, 0, 0, 0, 0);
}

int main(void)
{
    /* Every starting quadrant and both directions; full turn = 24 steps. */
    const unsigned int cardinal[4][2] = {{1920, 768}, {1024, 1472}, {128, 768}, {1024, 64}};
    for (int start = 0; start < 4; ++start) {
        for (int direction = -1; direction <= 1; direction += 2) {
            int i = start;
            expect(cardinal[i][0], cardinal[i][1], 10, 0, 0, 0);
            for (int step = 0; step < 4; ++step) {
                i = (i + direction + 4) % 4;
                expect(cardinal[i][0], cardinal[i][1], 10, 0, 0, -direction * 6);
            }
            lift();
        }
    }

    /* Center-origin pointer motion stays pointer motion on reaching the rim. */
    expect(1024, 768, 10, 0, 0, 0);
    expect(1052, 790, 10, 8, -8, 0);
    expect(1920, 790, 10, 248, 0, 0);
    lift();

    /* Ring width is configurable, not a fixed hardware side zone. */
    expect(1860, 768, 10, 0, 0, 0);
    assert(state.scrolling);
    lift();
    config.rim_percent = 5;
    expect(1860, 768, 10, 0, 0, 0);
    assert(!state.scrolling);
    lift();
    config.rim_percent = 10;

    /* A touch beginning in the rim never moves the pointer. A trip through
     * the center invalidates the angle until a new valid point appears.
     */
    expect(1920, 768, 10, 0, 0, 0);
    expect(1024, 768, 10, 0, 0, 0);
    expect(128, 768, 10, 0, 0, 0);
    expect(1024, 64, 10, 0, 0, -6);
    expect(1024, 1472, 10, 0, 0, 0); /* discontinuity */
    lift();
    assert(!state.touching && state.wheel_remainder == 0);

    /* Preserve sub-step motion, then cancel it on lift. */
    expect(1920, 768, 10, 0, 0, 0);
    expect(1920, 790, 10, 0, 0, 0);
    assert(state.wheel_remainder < 0);
    expect(1920, 768, 10, 0, 0, 0);
    assert(state.wheel_remainder == 0);
    expect(1920, 790, 10, 0, 0, 0);
    lift();
    expect(1920, 768, 10, 0, 0, 0);
    assert(state.wheel_remainder == 0);
    lift();

    /* Fractional pointer motion accumulates, no teleport after release;
     * a zero-pressure sample with nonzero coordinates also releases.
     */
    expect(1024, 768, 10, 0, 0, 0);
    expect(1025, 768, 10, 0, 0, 0);
    expect(1028, 768, 10, 1, 0, 0);
    expect(1028, 768, 0, 0, 0, 0);
    expect(128, 768, 10, 0, 0, 0);
    lift();

    config.pointer_divisor = 1;
    expect(1024, 768, 10, 0, 0, 0);
    expect(1920, 768, 10, 255, 0, 0);
    expect(128, 768, 10, -256, 0, 0);
    lift();
    return 0;
}
