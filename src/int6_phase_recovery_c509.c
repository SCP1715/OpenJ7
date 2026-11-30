#include "openj7/int6_phase_recovery_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0xB1) SYSCON;
__sfr __at (0xE8) P4;
__sfr __at (0xF6) CMEN;
#else
#error "int6_phase_recovery_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_recover_phase_c509(openj7_int6_phase_state *state)
{
    const uint8_t rmap_mask = 0x10U;
    uint8_t previous_rmap;
    uint8_t previous_eal;

    if (state == 0) {
        return 0U;
    }

    previous_eal = EAL;
    EAL = 0U;
    previous_rmap = SYSCON & rmap_mask;
    if (previous_rmap != 0U) {
        SYSCON &= (uint8_t)~rmap_mask;
    }

    state->compare_enable = CMEN;
    state->port4_latch = P4;
    if (openj7_int6_recover_phase(state) == 0U) {
        if (previous_rmap != 0U) {
            SYSCON |= rmap_mask;
        }
        EAL = previous_eal;
        return 0U;
    }

    CMEN &= 0x0FU;
    P4 |= 0xF0U;
    CMEN |= 0xF0U;
    state->compare_enable = CMEN;
    state->port4_latch = P4;

    if (previous_rmap != 0U) {
        SYSCON |= rmap_mask;
    }
    EAL = previous_eal;
    return 1U;
}
