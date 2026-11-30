#include "openj7/int6_cmu_event_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0xB1) SYSCON;
__sfr __at (0xE4) CML4;
__sfr __at (0xE5) CMH4;
__sfr __at (0xE6) CML5;
__sfr __at (0xE7) CMH5;
__sfr __at (0xE8) P4;
__sfr __at (0xF2) CML6;
__sfr __at (0xF3) CMH6;
__sfr __at (0xF4) CML7;
__sfr __at (0xF5) CMH7;
__sfr __at (0xF6) CMEN;
#else
#error "int6_cmu_event_c509 requires Keil C51 or SDCC MCS-51"
#endif

static uint8_t channel_mask(uint8_t channel) OPENJ7_INT6_BANKED_DEF
{
    return (uint8_t)(0x10U << (channel - 4U));
}

static void write_compare(uint8_t channel, uint16_t value)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t mask = channel_mask(channel);
    uint8_t low = (uint8_t)value;
    uint8_t high = (uint8_t)(value >> 8);

    CMEN &= (uint8_t)~mask;
    switch (channel) {
    case 4U:
        CMH4 = high;
        CML4 = low;
        break;
    case 5U:
        CMH5 = high;
        CML5 = low;
        break;
    case 6U:
        CMH6 = high;
        CML6 = low;
        break;
    default:
        CMH7 = high;
        CML7 = low;
        break;
    }
    CMEN |= mask;
}

uint8_t openj7_int6_cmu_event_apply_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_ccu_event_plan) plan)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t action_index;
    uint8_t previous_rmap;
    uint8_t previous_eal;
    const uint8_t rmap_mask = 0x10U;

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
            || ((action->port4_set_mask | action->port4_clear_mask)
                & 0x0FU) != 0U) {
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

    previous_eal = EAL;
    EAL = 0U;
    previous_rmap = SYSCON & rmap_mask;
    if (previous_rmap != 0U) {
        SYSCON &= (uint8_t)~rmap_mask;
    }

    for (action_index = 0U; action_index < plan->action_count;
        ++action_index) {
        const openj7_ccu_event_action *action =
            &plan->actions[action_index];
        uint8_t write_index;

        for (write_index = 0U; write_index < action->write_count;
            ++write_index) {
            write_compare(action->writes[write_index].channel,
                action->writes[write_index].compare_value);
        }
        P4 = (uint8_t)((P4 & (uint8_t)~action->port4_clear_mask)
            | action->port4_set_mask);
    }

    if (previous_rmap != 0U) {
        SYSCON |= rmap_mask;
    }
    EAL = previous_eal;
    return 1U;
}
