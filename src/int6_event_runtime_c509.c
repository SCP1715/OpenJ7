#include "openj7/int6_event_runtime_c509.h"

#include "openj7/int6_cmu_event_c509.h"
#include "openj7/int6_event_counter_c509.h"

static uint8_t plan_is_valid(
    OPENJ7_XDATA_CONST_POINTER(openj7_ccu_event_plan) plan)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t action_index;

    if (plan == 0 || plan->action_count > OPENJ7_CCU_EVENT_MAX_ACTIONS) {
        return 0U;
    }
    for (action_index = 0U; action_index < plan->action_count;
        ++action_index) {
        const openj7_ccu_event_action *action =
            &plan->actions[action_index];
        uint8_t write_index;

        if (action->write_count > OPENJ7_CCU_EVENT_MAX_WRITES
            || (action->port4_set_mask & action->port4_clear_mask) != 0U
            || ((action->port4_set_mask | action->port4_clear_mask) & 0x0FU)
                != 0U) {
            return 0U;
        }
        for (write_index = 0U; write_index < action->write_count;
            ++write_index) {
            uint8_t channel = action->writes[write_index].channel;
            if (channel < 4U || channel > 7U) {
                return 0U;
            }
        }
    }
    return 1U;
}

uint8_t openj7_int6_event_runtime_apply_prefix_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result,
    uint16_t interval) OPENJ7_INT6_BANKED_DEF
{
    if (result == 0) {
        return 0U;
    }

    if (result->counter.route == OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT
        || result->counter.route == OPENJ7_INT6_EVENT_ROUTE_RESYNC) {
        if (result->has_ccu_plan != 0U) {
            return 0U;
        }
        return openj7_int6_event_counter_apply_c509(&result->counter,
            interval);
    }

    if (result->counter.route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || result->counter.port4_set_mask != 0U
        || result->has_ccu_plan > 1U
        || (result->has_ccu_plan != 0U
            && plan_is_valid(&result->ccu_plan) == 0U)) {
        return 0U;
    }

    return openj7_int6_event_counter_apply_c509(&result->counter,
        interval);
}

uint8_t openj7_int6_event_runtime_apply_schedule_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (result == 0) {
        return 0U;
    }
    if (result->counter.route == OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT
        || result->counter.route == OPENJ7_INT6_EVENT_ROUTE_RESYNC) {
        return result->has_ccu_plan == 0U;
    }
    if (result->counter.route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || result->counter.port4_set_mask != 0U
        || result->has_ccu_plan == 0U
        || plan_is_valid(&result->ccu_plan) == 0U) {
        return 0U;
    }
    return openj7_int6_cmu_event_apply_c509(&result->ccu_plan);
}

uint8_t openj7_int6_event_runtime_apply_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_result) result,
    uint16_t interval) OPENJ7_INT6_BANKED_DEF
{
    if (openj7_int6_event_runtime_apply_prefix_c509(result, interval) == 0U) {
        return 0U;
    }
    return openj7_int6_event_runtime_apply_schedule_c509(result);
}
