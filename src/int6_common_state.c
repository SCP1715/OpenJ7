#include "openj7/int6_common_state.h"

uint8_t openj7_int6_common_state_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_common_state) input,
    OPENJ7_XDATA_POINTER(openj7_int6_common_state) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (input == 0 || result == 0) {
        return 0U;
    }

    /* Keep the hot INT6 path off the narrow internal stack. */
    *result = *input;
    result->flags_26 |= 0x20U;
    if ((result->r5 & 0xF8U) != 0U) {
        result->flags_26 &= 0xF3U;
    }

    if ((result->flags_26 & 0x10U) != 0U || result->r7 != result->ram_3C) {
        result->flags_26 &= 0xEFU;
        return 1U;
    }

    if ((result->flags_26 & 0x08U) != 0U) {
        result->ram_34 = result->ram_30;
        result->ram_35 = result->ram_31;
        result->ram_33 = result->ram_32;
        result->ram_7F = result->ram_56;
        result->ram_30 = 0U;
        result->ram_31 = 0U;
        result->ram_32 = 0U;
        result->ram_56 = 0U;
    }

    result->ram_41 = (uint8_t)((result->ram_40 - result->ram_3D) & 0x03U);
    result->flags_28 |= 0x01U;
    result->timer_control |= 0x02U;
    result->ram_3C = result->ram_3E;
    result->ram_3D = result->ram_3F;
    result->flags_26 |= 0x18U;
    return 1U;
}
