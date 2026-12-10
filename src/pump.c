#include "pump.h"

#include "calibration_data.h"
#include "hal.h"

#define PUMP_20MS_TICKS_PER_SECOND 50u

OPENJ7_BIT g_pump_request;

static OPENJ7_XDATA uint8_t pump_prime_seconds;
static OPENJ7_XDATA uint8_t pump_prime_limit_seconds;
#if defined(__SDCC)
__data __at (0x48) uint8_t pump_20ms_subticks;
#else
static uint8_t pump_20ms_subticks;
#endif

void Pump_Init(void)
{
    pump_prime_seconds = 0u;
    pump_prime_limit_seconds =
        Calibration_Scalar_J7_024_vremya_raboty_benzonasosa_do_puska[0];
    pump_20ms_subticks = 0u;
    g_pump_request = 1u;
    /* code_4353: насос задаётся через F9A7.3. */
    HAL_DA10_Set_LowBank_Mask(0x08u, 1u);
}

void Pump_Calculate(uint16_t rpm)
{
    /* Вызывается раз на 20 мс; ASM меняет F828 только на RAM_29.1. */
    ++pump_20ms_subticks;
    if (pump_20ms_subticks == PUMP_20MS_TICKS_PER_SECOND) {
        pump_20ms_subticks = 0u;
        if (pump_prime_seconds != 0xFFu) {
            ++pump_prime_seconds;
        }
    }

    if (rpm != 0u) {
        g_pump_request = 1u;
    } else {
        g_pump_request = pump_prime_seconds < pump_prime_limit_seconds
            ? 1u : 0u;
    }

    HAL_DA10_Set_LowBank_Mask(0x08u, g_pump_request);
}

#if defined(OPENJ7_TEST_PUMP)
uint8_t Pump_Smoke_Check(void)
{
    uint8_t tick;

    Pump_Init();
    for (tick = 0u; tick < 149u; ++tick) {
        Pump_Calculate(0u);
        if (g_pump_request == 0u) {
            return 0u;
        }
    }
    Pump_Calculate(0u);
    if (g_pump_request != 0u) {
        return 0u;
    }
    Pump_Calculate(1000u);
    if (g_pump_request == 0u) {
        return 0u;
    }
    Pump_Calculate(0u);
    return g_pump_request == 0u ? 1u : 0u;
}
#endif
