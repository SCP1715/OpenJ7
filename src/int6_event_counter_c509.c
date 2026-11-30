#include "openj7/int6_event_counter_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0xB1) SYSCON;
__sfr __at (0x90) P1;
__sfr __at (0xC0) IRCON;
__sfr __at (0xC1) CCEN;
__sfr __at (0xC6) CCL3;
__sfr __at (0xC7) CCH3;
__sfr __at (0xE8) P4;
__sfr __at (0xF6) CMEN;
#else
#error "int6_event_counter_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_event_counter_apply_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_counter_result) result,
    uint16_t interval)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t previous_eal;
    uint16_t compare;
    const uint8_t rmap_mask = 0x10U;
    uint8_t previous_rmap;

    if (result == 0) {
        return 0U;
    }

    if (result->route == OPENJ7_INT6_EVENT_ROUTE_RESET_INPUT) {
        return (uint8_t)(result->compare_enable_clear_mask == 0U
            && result->compare_enable_set_mask == 0U
            && result->port1_set_mask == 0U && result->port4_set_mask == 0U
            && result->clear_ircon0_5 == 0U
            && result->add_interval_to_compare == 0U);
    }

    if (result->route == OPENJ7_INT6_EVENT_ROUTE_RESYNC) {
        if (result->compare_enable_clear_mask != 0xF0U
            || result->compare_enable_set_mask != 0xF0U
            || result->port1_set_mask != 0U
            || result->port4_set_mask != 0xF0U
            || result->clear_ircon0_5 != 0U
            || result->add_interval_to_compare != 0U) {
            return 0U;
        }

        previous_eal = EAL;
        EAL = 0U;
        previous_rmap = SYSCON & rmap_mask;
        if (previous_rmap != 0U) {
            SYSCON &= (uint8_t)~rmap_mask;
        }
        CMEN &= 0x0FU;
        P4 |= 0xF0U;
        CMEN |= 0xF0U;
        if (previous_rmap != 0U) {
            SYSCON |= rmap_mask;
        }
        EAL = previous_eal;
        return 1U;
    }

    if (result->route != OPENJ7_INT6_EVENT_ROUTE_SCHEDULE
        || result->port4_set_mask != 0U) {
        return 0U;
    }

    previous_eal = EAL;
    EAL = 0U;

    if (result->compare_enable_clear_mask != 0U) {
        CCEN &= (uint8_t)~result->compare_enable_clear_mask;
    }
    CCEN |= result->compare_enable_set_mask;
    P1 |= result->port1_set_mask;

    if (result->add_interval_to_compare != 0U) {
        compare = (uint16_t)(((uint16_t)CCH3 << 8) | CCL3);
        compare = (uint16_t)(compare + interval);
        CCL3 = (uint8_t)compare;
        CCH3 = (uint8_t)(compare >> 8);
    }

    if (result->clear_ircon0_5 != 0U) {
        IRCON &= 0xDFU;
    }

    EAL = previous_eal;
    return 1U;
}
