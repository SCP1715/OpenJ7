#ifndef OPENJ7_CCU_EVENT_SCHEDULE_H
#define OPENJ7_CCU_EVENT_SCHEDULE_H

#include "openj7/types.h"

enum {
    OPENJ7_CCU_EVENT_P4_4 = 0x10U,
    OPENJ7_CCU_EVENT_P4_5 = 0x20U,
    OPENJ7_CCU_EVENT_P4_6 = 0x40U,
    OPENJ7_CCU_EVENT_P4_7 = 0x80U,
    OPENJ7_CCU_EVENT_MAX_ACTIONS = 4U,
    OPENJ7_CCU_EVENT_MAX_WRITES = 2U
};

typedef struct openj7_ccu_event_write {
    uint8_t channel;
    uint16_t compare_value;
} openj7_ccu_event_write;

typedef struct openj7_ccu_event_action {
    uint8_t write_count;
    openj7_ccu_event_write writes[OPENJ7_CCU_EVENT_MAX_WRITES];
    uint8_t port4_set_mask;
    uint8_t port4_clear_mask;
} openj7_ccu_event_action;

typedef struct openj7_ccu_event_plan {
    uint8_t action_count;
    openj7_ccu_event_action actions[OPENJ7_CCU_EVENT_MAX_ACTIONS];
} openj7_ccu_event_plan;

/*
 * Event indices are the runtime bytes RAM_10/12/14/16; fractions are the
 * adjacent RAM_11/13/15/17 bytes. The result preserves branch order.
 */
uint8_t openj7_ccu_event_plan_build(uint8_t event_index,
    const uint8_t *event_indices, uint8_t output_mode,
    uint8_t option_0d_5, uint8_t flag_2a_2, uint8_t flag_68,
    uint16_t base_count, uint16_t event_interval,
    const uint8_t *fractions,
    OPENJ7_XDATA_POINTER(openj7_ccu_event_plan) plan);

#endif
