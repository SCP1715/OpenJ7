#include "openj7/serial_clock.h"

#include <assert.h>
#include <stdint.h>

static void computes_reload_from_the_verified_formula(void)
{
    uint16_t reload = 0U;

    assert(openj7_serial_compute_reload(16000000UL, 5208UL, &reload)
        == OPENJ7_SERIAL_OK);
    assert(reload == 0x03D0U);

    assert(openj7_serial_compute_reload(16000000UL, 9600UL, &reload)
        == OPENJ7_SERIAL_OK);
    assert(reload == 998U);
}

static void rejects_invalid_and_unrepresentable_rates(void)
{
    uint16_t reload = 0xA55AU;

    assert(openj7_serial_compute_reload(0U, 9600U, &reload)
        == OPENJ7_SERIAL_INVALID_ARGUMENT);
    assert(openj7_serial_compute_reload(16000000UL, 0U, &reload)
        == OPENJ7_SERIAL_INVALID_ARGUMENT);
    assert(openj7_serial_compute_reload(16000000UL, 9600U, NULL)
        == OPENJ7_SERIAL_INVALID_ARGUMENT);
    assert(openj7_serial_compute_reload(16000000UL, 1U, &reload)
        == OPENJ7_SERIAL_OUT_OF_RANGE);
    assert(reload == 0xA55AU);
}

int main(void)
{
    computes_reload_from_the_verified_formula();
    rejects_invalid_and_unrepresentable_rates();
    return 0;
}
