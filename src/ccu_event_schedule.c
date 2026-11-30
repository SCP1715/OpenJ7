#include "openj7/ccu_event_schedule.h"

#include "openj7/ccu_event_value.h"

#define OPENJ7_CCU_ADD_WRITE(action_, channel_, fraction_) \
    do { \
        (action_)->writes[(action_)->write_count].channel = (channel_); \
        (action_)->writes[(action_)->write_count].compare_value = \
            openj7_ccu_event_compare_value(base_count, event_interval, \
                (uint8_t)(fraction_)); \
        ++(action_)->write_count; \
    } while (0)

uint8_t openj7_ccu_event_plan_build(uint8_t event_index,
    const uint8_t *event_indices, uint8_t output_mode,
    uint8_t option_0d_5, uint8_t flag_2a_2, uint8_t flag_68,
    uint16_t base_count, uint16_t event_interval,
    const uint8_t *fractions,
    OPENJ7_XDATA_POINTER(openj7_ccu_event_plan) plan)
{
    uint8_t index;
    openj7_ccu_event_action *action;
    uint8_t even_channel;
    uint8_t odd_channel;
    uint8_t selected;

    if (event_indices == 0 || fractions == 0 || plan == 0) {
        return 0U;
    }

    plan->action_count = 0U;
    for (index = 0U; index < OPENJ7_CCU_EVENT_MAX_ACTIONS; ++index) {
        plan->actions[index].write_count = 0U;
        plan->actions[index].port4_set_mask = 0U;
        plan->actions[index].port4_clear_mask = 0U;
    }

    if (event_index == event_indices[0]) {
        action = &plan->actions[plan->action_count++];
        action->write_count = 0U;
        action->port4_set_mask = 0U;
        action->port4_clear_mask = 0U;
        even_channel = 4U;
        odd_channel = 7U;
        selected = 1U;

        if (option_0d_5 != 0U) {
            OPENJ7_CCU_ADD_WRITE(action, even_channel, fractions[0]);
            OPENJ7_CCU_ADD_WRITE(action, odd_channel, fractions[0]);
        } else if ((output_mode == 3U) || (output_mode == 0U)) {
            if ((output_mode == 3U && even_channel == 4U)
                || (output_mode == 0U && even_channel == 6U)) {
                OPENJ7_CCU_ADD_WRITE(action, even_channel, fractions[0]);
            }
        } else if ((output_mode == 1U && odd_channel == 7U)
            || (output_mode == 2U && odd_channel == 5U)) {
            OPENJ7_CCU_ADD_WRITE(action, odd_channel, fractions[0]);
        } else {
            selected = 0U;
        }

        if (action->write_count == 0U) {
            selected = 0U;
        }
        if (selected == 0U) {
            --plan->action_count;
        } else if (flag_68 != 0U) {
            if (action->write_count == 2U) {
                action->port4_clear_mask = (uint8_t)(
                    (uint8_t)(1U << even_channel)
                    | (uint8_t)(1U << odd_channel));
            } else {
                action->port4_clear_mask =
                    (uint8_t)(1U << action->writes[0].channel);
            }
        }
    }

    if (event_index == event_indices[1] && flag_2a_2 == 0U) {
        action = &plan->actions[plan->action_count++];
        action->write_count = 0U;
        action->port4_set_mask = 0U;
        action->port4_clear_mask = 0U;
        OPENJ7_CCU_ADD_WRITE(action, 4U, fractions[1]);
        OPENJ7_CCU_ADD_WRITE(action, 7U, fractions[1]);
        action->port4_set_mask = (uint8_t)((1U << 4U) | (1U << 7U));
    }

    if (event_index == event_indices[2]) {
        if (output_mode == 2U) {
            even_channel = 5U;
        } else if (output_mode == 0U && option_0d_5 == 0U) {
            even_channel = 6U;
        } else {
            even_channel = 0xFFU;
        }

        if (even_channel != 0xFFU) {
            action = &plan->actions[plan->action_count++];
            action->write_count = 0U;
            action->port4_set_mask = 0U;
            action->port4_clear_mask = 0U;
            OPENJ7_CCU_ADD_WRITE(action, even_channel, fractions[2]);
            if (flag_68 != 0U) {
                action->port4_clear_mask =
                    (uint8_t)(1U << even_channel);
            }
        }
    }

    if (event_index == event_indices[3] && flag_2a_2 == 0U) {
        action = &plan->actions[plan->action_count++];
        action->write_count = 0U;
        action->port4_set_mask = 0U;
        action->port4_clear_mask = 0U;
        OPENJ7_CCU_ADD_WRITE(action, 6U, fractions[3]);
        OPENJ7_CCU_ADD_WRITE(action, 5U, fractions[3]);
        action->port4_set_mask = (uint8_t)((1U << 6U) | (1U << 5U));
    }

    return 1U;
}

#undef OPENJ7_CCU_ADD_WRITE
