/* SPDX-License-Identifier: MIT */
#define DT_DRV_COMPAT test_pinnacle_packet

#include <drivers/behavior.h>
#include <zmk/behavior.h>

void pinnacle_emul_report_packet(uint32_t packet);

static int report(struct zmk_behavior_binding *binding, struct zmk_behavior_binding_event event) {
    pinnacle_emul_report_packet(binding->param1);
    return ZMK_BEHAVIOR_OPAQUE;
}

static const struct behavior_driver_api packet_api = {.binding_pressed = report};

BEHAVIOR_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL,
                        CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &packet_api);
