#include "openj7/ccu_event_value.h"

#include <assert.h>
#include <stdint.h>

static uint16_t reference_value(uint16_t base_count,
    uint16_t event_interval, uint8_t event_fraction)
{
    uint32_t doubled = ((uint32_t)event_interval * 2U) & 0xFFFFU;
    uint32_t product = doubled * event_fraction;

    return (uint16_t)(base_count + (uint16_t)(product >> 8));
}

int main(void)
{
    uint32_t interval;
    uint32_t fraction;

    assert(openj7_ccu_event_compare_value(0x1234U, 0x1234U, 0x80U)
        == 0x2468U);
    assert(openj7_ccu_event_compare_value(0xFFFFU, 0xFFFFU, 0xFFU)
        == reference_value(0xFFFFU, 0xFFFFU, 0xFFU));
    assert(openj7_ccu_event_compare_value(0x0000U, 0x8000U, 0xFFU)
        == 0x0000U);

    for (interval = 0U; interval <= 0xFFFFU; ++interval) {
        for (fraction = 0U; fraction <= 0xFFU; ++fraction) {
            uint16_t base_count = (uint16_t)(interval
                + (fraction * 257U));
            uint16_t actual = openj7_ccu_event_compare_value(base_count,
                (uint16_t)interval, (uint8_t)fraction);

            assert(actual == reference_value(base_count,
                (uint16_t)interval, (uint8_t)fraction));
        }
    }

    return 0;
}
