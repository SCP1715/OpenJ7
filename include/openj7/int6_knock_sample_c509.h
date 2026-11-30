#ifndef OPENJ7_INT6_KNOCK_SAMPLE_C509_H
#define OPENJ7_INT6_KNOCK_SAMPLE_C509_H

#include "openj7/int6_knock_sample.h"

/* Starts ADC channel 7 and applies the modeled knock-sample state. */
uint8_t openj7_int6_knock_sample_c509(uint8_t event_index,
    uint8_t knock_path_enabled, uint8_t flags_28, uint8_t knock_low,
    uint8_t base_knock, uint16_t poll_budget,
    openj7_int6_knock_sample_result *result) OPENJ7_INT6_BANKED_DECL;

#endif
