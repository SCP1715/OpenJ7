#include "openj7/int6_common_state_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0x88) TCON;
#else
#error "int6_common_state_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_common_state_step_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_common_state) input,
    OPENJ7_XDATA_POINTER(openj7_int6_common_state) result)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t previous_eal;

    if (openj7_int6_common_state_step(input, result) == 0U) {
        return 0U;
    }

    if ((result->timer_control & 0x02U) == 0U) {
        return 1U;
    }

    previous_eal = EAL;
    EAL = 0U;
    TCON |= 0x02U;
    EAL = previous_eal;
    return 1U;
}
