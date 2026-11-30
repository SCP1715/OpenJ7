#include "openj7/int6_phase_compare_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0xB1) SYSCON;
__sfr __at (0xE6) CML5;
__sfr __at (0xE7) CMH5;
__sfr __at (0xE8) P4;
__sfr __at (0xF2) CML6;
__sfr __at (0xF3) CMH6;
__sfr __at (0xF6) CMEN;
#else
#error "int6_phase_compare_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_phase_compare_c509_apply(uint16_t compare_6,
    uint16_t compare_5) OPENJ7_INT6_BANKED_DEF
{
    const uint8_t rmap_mask = 0x10U;
    uint8_t previous_rmap;
    uint8_t previous_eal;

    previous_eal = EAL;
    EAL = 0U;
    previous_rmap = SYSCON & rmap_mask;
    if (previous_rmap != 0U) {
        SYSCON &= (uint8_t)~rmap_mask;
    }

    CMEN &= 0xBFU;
    CMH6 = (uint8_t)(compare_6 >> 8);
    CML6 = (uint8_t)compare_6;
    CMEN |= 0x40U;
    P4 |= 0x40U;

    CMEN &= 0xDFU;
    CMH5 = (uint8_t)(compare_5 >> 8);
    CML5 = (uint8_t)compare_5;
    CMEN |= 0x20U;
    P4 |= 0x20U;

    if (previous_rmap != 0U) {
        SYSCON |= rmap_mask;
    }
    EAL = previous_eal;
    return 1U;
}
