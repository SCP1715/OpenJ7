#include "openj7/serial_clock.h"

#define OPENJ7_UINT32_MAX 0xFFFFFFFFUL

openj7_serial_status openj7_serial_compute_reload(
    uint32_t oscillator_hz, uint32_t target_baud, uint16_t *reload)
{
    uint32_t baud_divisor;
    uint32_t denominator;

    if (oscillator_hz == 0U || target_baud == 0U || reload == 0) {
        return OPENJ7_SERIAL_INVALID_ARGUMENT;
    }
    if (target_baud > OPENJ7_UINT32_MAX / 64U) {
        return OPENJ7_SERIAL_OUT_OF_RANGE;
    }
    baud_divisor = target_baud * 64U;
    if (oscillator_hz > OPENJ7_UINT32_MAX - baud_divisor / 2U) {
        return OPENJ7_SERIAL_OUT_OF_RANGE;
    }

    denominator = (oscillator_hz + baud_divisor / 2U) / baud_divisor;
    if (denominator == 0U || denominator > 1024U) {
        return OPENJ7_SERIAL_OUT_OF_RANGE;
    }
    *reload = (uint16_t)(1024U - denominator);
    return OPENJ7_SERIAL_OK;
}
