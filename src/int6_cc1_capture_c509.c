#include "openj7/int6_cc1_capture_c509.h"
#include "openj7/c509_idata_symbols.h"

#if defined(__C51__)
#include <REG509.H>
volatile unsigned char xdata OPENJ7_INT6_CC1_XRAM_MIRROR[14] _at_ 0xF9DD;
volatile unsigned char xdata OPENJ7_INT6_CC1_XRAM_POINTER _at_ 0xF9EB;
#elif defined(__SDCC_mcs51)
__xdata __at (0xF9DD) volatile uint8_t OPENJ7_INT6_CC1_XRAM_MIRROR[14];
__xdata __at (0xF9EB) volatile uint8_t OPENJ7_INT6_CC1_XRAM_POINTER;
__sbit __at (0xAF) EAL;
__sfr __at (0xC6) CCL3;
__sfr __at (0xC7) CCH3;
#else
#error "int6_cc1_capture_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_cc1_capture_apply_c509(
    const openj7_int6_cc1_capture_result *result) OPENJ7_INT6_BANKED_DEF
{
    uint8_t previous_eal;
    uint8_t ring_offset;

    if (result == 0 || result->internal_pointer_address != 0xBEU
        || result->ring_pointer_address != 0xF9EBU
        || result->flags_28_set_mask != 0x40U
        || result->internal_ring_address < 0xB0U
        || result->internal_ring_address > 0xBCU
        || (result->internal_ring_address & 1U) != 0U
        || result->ring_pointer != result->internal_ring_address) {
        return 0U;
    }

    ring_offset = (uint8_t)(result->internal_ring_address - 0xB0U);
    if (result->ring_address != (uint16_t)(0xF9DDU + ring_offset)) {
        return 0U;
    }

    previous_eal = EAL;
    EAL = 0U;

    OPENJ7_INT6_CC1_XRAM_MIRROR[ring_offset] = result->data_low;
    OPENJ7_INT6_CC1_XRAM_MIRROR[ring_offset + 1U] = result->data_high;
    OPENJ7_INT6_FLAGS_BYTE |= result->flags_28_set_mask;
    OPENJ7_INT6_CC1_XRAM_POINTER = result->ring_pointer;

    EAL = previous_eal;
    return 1U;
}

uint8_t openj7_int6_cc1_capture_live_c509(uint8_t event_slot,
    uint8_t flags_26, uint16_t previous_compare, uint8_t ring_pointer,
    openj7_int6_cc1_capture_result *result) OPENJ7_INT6_BANKED_DEF
{
    uint16_t compare_value;

    if (result == 0) {
        return 0U;
    }

    compare_value = (uint16_t)(((uint16_t)CCH3 << 8) | CCL3);
    if (openj7_int6_cc1_capture_plan(event_slot, flags_26, compare_value,
            previous_compare, ring_pointer, result) == 0U) {
        return 0U;
    }

    return openj7_int6_cc1_capture_apply_c509(result);
}
