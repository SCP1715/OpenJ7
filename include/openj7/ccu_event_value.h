#ifndef OPENJ7_CCU_EVENT_VALUE_H
#define OPENJ7_CCU_EVENT_VALUE_H

#include "openj7/types.h"

/* Calculates the compare count from the raw 16-bit event interval/fraction. */
uint16_t openj7_ccu_event_compare_value(uint16_t base_count,
    uint16_t event_interval, uint8_t event_fraction);

#endif
