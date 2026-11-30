#include "openj7/knock_window_c509.h"
#include "openj7/timer0_event_c509.h"

#if !defined(__SDCC_mcs51)
#error "This runtime smoke test requires SDCC MCS-51"
#endif

__sbit __at (0xAF) OPENJ7_KNOCK_TEST_EAL;
__sfr __at (0x81) OPENJ7_KNOCK_TEST_SP;
__idata __at (0x4C) volatile uint8_t OPENJ7_KNOCK_TEST_START;
__idata __at (0x72) volatile uint8_t OPENJ7_KNOCK_TEST_STOP;
__xdata __at (0xF8FC) volatile uint8_t openj7_knock_window_smoke_result;
__xdata __at (0xF8FD) volatile uint8_t openj7_knock_window_initial_sp;
__code __at (0x6140) const uint8_t openj7_knock_window_code_index = 0x88U;
__code __at (0x65E4) const uint8_t openj7_knock_window_code_start = 10U;
__code __at (0x6604) const uint8_t openj7_knock_window_code_stop = 30U;

static void openj7_knock_window_smoke_body(void)
{
    uint8_t stage = 0U;

    OPENJ7_KNOCK_TEST_START = 0xAAU;
    OPENJ7_KNOCK_TEST_STOP = 0x55U;
    OPENJ7_KNOCK_TEST_EAL = 1;
    if (openj7_knock_window_initialize_code_c509(4U) != 0U) {
        stage |= 0x01U;
    }
    if (OPENJ7_KNOCK_TEST_START == 0x1DU
        && OPENJ7_KNOCK_TEST_STOP == 0x12U
        && OPENJ7_KNOCK_TEST_EAL != 0U) {
        stage |= 0x02U;
    }

    if (openj7_timer0_event_c509_set_indices(0x12U, 0x1DU) != 0U
        && OPENJ7_KNOCK_TEST_START == 0x12U
        && OPENJ7_KNOCK_TEST_STOP == 0x1DU
        && OPENJ7_KNOCK_TEST_EAL != 0U) {
        stage |= 0x04U;
    }
    if (openj7_timer0_event_c509_set_indices(0x1EU, 0U) == 0U
        && OPENJ7_KNOCK_TEST_START == 0x12U
        && OPENJ7_KNOCK_TEST_STOP == 0x1DU
        && OPENJ7_KNOCK_TEST_EAL != 0U) {
        stage |= 0x08U;
    }
    OPENJ7_KNOCK_TEST_EAL = 0U;
    if (openj7_timer0_event_c509_set_indices(0x0AU, 0x0BU) != 0U
        && OPENJ7_KNOCK_TEST_START == 0x0AU
        && OPENJ7_KNOCK_TEST_STOP == 0x0BU
        && OPENJ7_KNOCK_TEST_EAL == 0U) {
        stage |= 0x10U;
    }
    openj7_knock_window_smoke_result = stage;
}

void main(void) __naked
{
    __asm
        mov dptr, #0xF8FD
        mov a, 0x81
        movx @dptr, a
        lcall _openj7_knock_window_smoke_body
        ret
    __endasm;
}
