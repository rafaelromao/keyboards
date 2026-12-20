/* SPDX-License-Identifier: MIT */
/*
 * Native-test-only stand-in for a Cirque Pinnacle on the emulated I2C bus.
 * It answers the register protocol the driver speaks, replays the packets a
 * test asks for and raises the data-ready line; every register write and
 * packet read is printed, which is what the test reads back.
 */
#define DT_DRV_COMPAT cirque_pinnacle

#include <zephyr/device.h>
#include <zephyr/drivers/emul.h>
#include <zephyr/drivers/gpio.h>
#include <zephyr/drivers/gpio/gpio_emul.h>
#include <zephyr/drivers/i2c.h>
#include <zephyr/drivers/i2c_emul.h>
#include <zephyr/sys/printk.h>
#include <zephyr/sys/util.h>

#define REG_FIRMWARE_ID 0x00
#define REG_FIRMWARE_VERSION 0x01
#define REG_STATUS1 0x02
#define REG_SYS_CONFIG1 0x03
#define REG_FEED_CONFIG1 0x04
#define FEED_CONFIG1_ABSOLUTE BIT(1)
#define REG_PACKET_BYTE0 0x12
#define REG_PACKET_BYTE2 0x14
#define REG_ERA_VALUE 0x1B
#define REG_ERA_ADDR_HIGH 0x1C
#define REG_ERA_ADDR_LOW 0x1D
#define REG_ERA_CTRL 0x1E
#define REG_PRODUCT_ID 0x1F
#define REG_COUNT 0x20

#define STATUS1_SW_DR BIT(2)
#define STATUS1_SW_CC BIT(3)
#define SYS_CONFIG1_RESET BIT(0)
#define ERA_CTRL_READ BIT(0)
#define ERA_CTRL_WRITE BIT(1)
#define ERA_REG_CONFIG 0x0187

#define READ_MASK 0xA0
#define WRITE_MASK 0x80
#define COMMAND_MASK 0xE0
#define ADDRESS_MASK 0x1F

/* Low bits the driver must keep when it sets the sensitivity (top two bits). */
#define ERA_CONFIG_AT_RESET 0x15

struct pinnacle_emul_data {
    uint8_t reg[REG_COUNT];
    uint8_t era_config;
    uint8_t read_address;
    bool    data_ready;
};

struct pinnacle_emul_cfg {
    struct gpio_dt_spec data_ready;
};

static void set_data_ready(const struct emul *target, bool level) {
    const struct pinnacle_emul_cfg *cfg  = target->cfg;
    struct pinnacle_emul_data      *data = target->data;

    /* The line idles low; the driver only makes it an input once it is set up. */
    if (data->data_ready != level) {
        data->data_ready = level;
        gpio_emul_input_set(cfg->data_ready.port, cfg->data_ready.pin, level);
    }
}

static void extended_access(const struct emul *target, uint8_t control) {
    struct pinnacle_emul_data *data    = target->data;
    uint16_t                   address = (data->reg[REG_ERA_ADDR_HIGH] << 8) | data->reg[REG_ERA_ADDR_LOW];

    if (address != ERA_REG_CONFIG) {
        printk("PINNACLE_EMUL unexpected extended register 0x%04x\n", address);
    } else if (control & ERA_CTRL_WRITE) {
        data->era_config = data->reg[REG_ERA_VALUE];
        printk("PINNACLE_EMUL era_write addr=0x%04x value=0x%02x\n", address, data->era_config);
    } else if (control & ERA_CTRL_READ) {
        data->reg[REG_ERA_VALUE] = data->era_config;
    }
    data->reg[REG_STATUS1] |= STATUS1_SW_CC;
    /* The real part clears the control register when the access is done. */
    data->reg[REG_ERA_CTRL] = 0;
}

static void write_register(const struct emul *target, uint8_t address, uint8_t value) {
    struct pinnacle_emul_data *data = target->data;

    printk("PINNACLE_EMUL write reg=0x%02x value=0x%02x\n", address, value);
    switch (address) {
        case REG_STATUS1:
            data->reg[REG_STATUS1] = value;
            if (!(value & STATUS1_SW_DR)) {
                set_data_ready(target, false);
            }
            break;
        case REG_SYS_CONFIG1:
            if (value & SYS_CONFIG1_RESET) {
                /* Power-on reset ends with "calibration complete". */
                data->reg[REG_STATUS1] |= STATUS1_SW_CC;
            }
            data->reg[REG_SYS_CONFIG1] = value & ~SYS_CONFIG1_RESET;
            break;
        case REG_ERA_CTRL:
            extended_access(target, value);
            break;
        default:
            data->reg[address] = value;
            break;
    }
}

static int pinnacle_emul_transfer(const struct emul *target, struct i2c_msg *msgs, int num_msgs, int addr) {
    struct pinnacle_emul_data *data = target->data;

    for (int m = 0; m < num_msgs; m++) {
        struct i2c_msg *msg = &msgs[m];

        if (msg->flags & I2C_MSG_READ) {
            if (data->read_address >= REG_PACKET_BYTE0 && data->read_address < REG_ERA_VALUE) {
                printk("PINNACLE_EMUL packet_read reg=0x%02x len=%u\n", data->read_address, msg->len);
            }
            for (uint32_t i = 0; i < msg->len; i++) {
                msg->buf[i]        = data->reg[data->read_address];
                data->read_address = (data->read_address + 1) & ADDRESS_MASK;
            }
        } else if (msg->len == 1 && (msg->buf[0] & COMMAND_MASK) == READ_MASK) {
            data->read_address = msg->buf[0] & ADDRESS_MASK;
        } else {
            if (msg->len % 2) {
                return -EIO;
            }
            for (uint32_t i = 0; i < msg->len; i += 2) {
                if ((msg->buf[i] & COMMAND_MASK) != WRITE_MASK) {
                    return -EIO;
                }
                write_register(target, msg->buf[i] & ADDRESS_MASK, msg->buf[i + 1]);
            }
        }
    }

    return 0;
}

static const struct i2c_emul_api pinnacle_emul_api = {.transfer = pinnacle_emul_transfer};

static int pinnacle_emul_init(const struct emul *target, const struct device *parent) {
    struct pinnacle_emul_data *data = target->data;

    data->reg[REG_FIRMWARE_ID]      = 0x07;
    /* Distinct synthetic read-only values to exercise diagnostic readback. */
    data->reg[REG_FIRMWARE_VERSION] = 0x25;
    data->reg[REG_PRODUCT_ID]      = 0x42;
    data->era_config               = ERA_CONFIG_AT_RESET;
    return 0;
}

static struct pinnacle_emul_data pinnacle_emul_data_0;

static const struct pinnacle_emul_cfg pinnacle_emul_cfg_0 = {
    .data_ready = GPIO_DT_SPEC_INST_GET(0, data_ready_gpios),
};

EMUL_DT_INST_DEFINE(0, pinnacle_emul_init, &pinnacle_emul_data_0, &pinnacle_emul_cfg_0, &pinnacle_emul_api, NULL);

void pinnacle_emul_report_packet(uint32_t packet) {
    const struct emul         *target = EMUL_DT_GET(DT_DRV_INST(0));
    struct pinnacle_emul_data *data   = target->data;

    uint8_t start = data->reg[REG_FEED_CONFIG1] & FEED_CONFIG1_ABSOLUTE ? REG_PACKET_BYTE2 : REG_PACKET_BYTE0;
    for (int i = 0; i < 4; i++) {
        data->reg[start + i] = packet >> (8 * (3 - i));
    }
    data->reg[REG_STATUS1] |= STATUS1_SW_DR;
    printk("PINNACLE_EMUL packet 0x%08x\n", packet);
    set_data_ready(target, false);
    set_data_ready(target, true);
}
