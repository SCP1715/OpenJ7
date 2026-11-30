#include "openj7/ccu_compare_c509.h"

#if defined(__C51__)
#include <REG509.H>
#define CCU_P4 P4
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0xE8) CCU_P4;
__sfr __at (0xB1) SYSCON;
__sfr __at (0xE4) CC1L4;
__sfr __at (0xE5) CC1H4;
__sfr __at (0xE6) CC1L5;
__sfr __at (0xE7) CC1H5;
__sfr __at (0xF2) CC1L6;
__sfr __at (0xF3) CC1H6;
__sfr __at (0xF4) CC1L7;
__sfr __at (0xF5) CC1H7;
__sfr __at (0xF6) CC1EN;
#else
#error "ccu_compare_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_ccu_compare_c509_program(uint8_t channel, uint16_t value)
{
    const uint8_t rmap_mask = 0x10U;
    uint8_t previous_rmap;
    uint8_t previous_eal;
    uint8_t enable_mask;
    uint8_t low_value = (uint8_t)value;
    uint8_t high_value = (uint8_t)(value >> 8);

    if (channel < 4U || channel > 7U) {
        return 0U;
    }

    previous_eal = EAL;
    EAL = 0U;
    previous_rmap = SYSCON & rmap_mask;
    /* CC1 channels 4..7 are mapped SFRs selected by SYSCON.RMAP. */
    SYSCON |= rmap_mask;
    switch (channel) {
    case 4U:
        enable_mask = 0x10U;
        CC1EN &= (uint8_t)~enable_mask;
        CC1H4 = high_value;
        CC1L4 = low_value;
        CC1EN |= enable_mask;
        break;
    case 5U:
        enable_mask = 0x20U;
        CC1EN &= (uint8_t)~enable_mask;
        CC1H5 = high_value;
        CC1L5 = low_value;
        CC1EN |= enable_mask;
        break;
    case 6U:
        enable_mask = 0x40U;
        CC1EN &= (uint8_t)~enable_mask;
        CC1H6 = high_value;
        CC1L6 = low_value;
        CC1EN |= enable_mask;
        break;
    case 7U:
        enable_mask = 0x80U;
        CC1EN &= (uint8_t)~enable_mask;
        CC1H7 = high_value;
        CC1L7 = low_value;
        CC1EN |= enable_mask;
        break;
    default:
        if (previous_rmap == 0U) {
            SYSCON &= (uint8_t)~rmap_mask;
        }
        EAL = previous_eal;
        return 0U;
    }
    if (previous_rmap == 0U) {
        SYSCON &= (uint8_t)~rmap_mask;
    }
    EAL = previous_eal;
    return 1U;
}

uint8_t openj7_ccu_compare_c509_apply_plan(
    const openj7_ccu_event_plan *plan)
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

    for (action_index = 0U; action_index < plan->action_count;
        ++action_index) {
        const openj7_ccu_event_action *action =
            &plan->actions[action_index];
        uint8_t write_index;

        for (write_index = 0U; write_index < action->write_count;
            ++write_index) {
            if (openj7_ccu_compare_c509_program(
                    action->writes[write_index].channel,
                    action->writes[write_index].compare_value) == 0U) {
                return 0U;
            }
        }
        CCU_P4 = (uint8_t)((CCU_P4 & (uint8_t)~action->port4_clear_mask)
            | action->port4_set_mask);
    }
    return 1U;
}
