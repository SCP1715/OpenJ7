#include "openj7/ccu_event_value.h"

uint16_t openj7_ccu_event_compare_value(uint16_t base_count,
    uint16_t event_interval, uint8_t event_fraction)
{
    uint16_t doubled_interval = (uint16_t)(event_interval << 1);
    uint8_t interval_low = (uint8_t)doubled_interval;
    uint8_t interval_high = (uint8_t)(doubled_interval >> 8);
    uint16_t low_product = (uint16_t)interval_low * event_fraction;
    uint16_t high_product = (uint16_t)interval_high * event_fraction;
    uint16_t scaled_interval = (uint16_t)((low_product >> 8)
        + high_product);

    return (uint16_t)(base_count + scaled_interval);
}
