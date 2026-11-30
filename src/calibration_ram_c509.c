#include "openj7/calibration_ram_c509.h"

#if defined(__C51__)
#include <REG509.H>
unsigned char xdata openj7_calibration_c509_pool[OPENJ7_CALIBRATION_RAM_BUDGET]
    _at_ 0xF400;
#elif defined(__SDCC_mcs51)
__sfr __at (0xB1) OPENJ7_SYSCON;
__sbit __at (0xAF) OPENJ7_EAL;
__xdata __at (0xF400) uint8_t openj7_calibration_c509_pool[
    OPENJ7_CALIBRATION_RAM_BUDGET];
#else
#error "calibration_ram_c509 requires Keil C51 or SDCC MCS-51"
#endif

static uint8_t enter_critical(void *context) OPENJ7_REENTRANT
{
    uint8_t previous_state;

    if (context != 0) {
        return 0U;
    }
#if defined(__C51__)
    previous_state = (uint8_t)EAL;
    EAL = 0;
#else
    previous_state = (uint8_t)OPENJ7_EAL;
    OPENJ7_EAL = 0;
#endif
    return previous_state;
}

static void leave_critical(void *context, uint8_t previous_state)
    OPENJ7_REENTRANT
{
    if (context != 0) {
#if defined(__C51__)
        EAL = 0;
#else
        OPENJ7_EAL = 0;
#endif
        return;
    }
#if defined(__C51__)
    EAL = previous_state != 0U;
#else
    OPENJ7_EAL = previous_state != 0U;
#endif
}

openj7_calibration_status openj7_calibration_ram_c509_init(
    openj7_calibration_bank *bank, openj7_calibration_map *maps,
    uint8_t map_count)
{
#if defined(__C51__)
    /* Matches the reference reset's SYSCON initialization before MOVX use. */
    SYSCON = 0U;
#else
    OPENJ7_SYSCON = 0U;
#endif
    return openj7_calibration_bank_init(bank, maps, map_count,
        openj7_calibration_c509_pool, OPENJ7_CALIBRATION_RAM_BUDGET,
        enter_critical, leave_critical, 0);
}
