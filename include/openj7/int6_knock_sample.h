#ifndef OPENJ7_INT6_KNOCK_SAMPLE_H
#define OPENJ7_INT6_KNOCK_SAMPLE_H

#include "openj7/types.h"

typedef struct openj7_int6_knock_sample_result {
    uint8_t flags_28;
    uint8_t knock_low;
    uint8_t adc_channel;
    uint8_t adc_low;
    uint8_t adc_started;
    uint8_t carry_out;
} openj7_int6_knock_sample_result;

/* Models the gated 0x0453..0x046A knock-ADC path. */
uint8_t openj7_int6_knock_sample_step(uint8_t event_index,
    uint8_t knock_path_enabled, uint8_t flags_28, uint8_t knock_low,
    uint8_t adc_high, uint8_t base_knock, uint8_t carry_in,
    openj7_int6_knock_sample_result *result) OPENJ7_INT6_BANKED_DECL;

#endif
