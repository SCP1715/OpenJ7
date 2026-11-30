#ifndef OPENJ7_IDLE_SPARK_CORRECTION_H
#define OPENJ7_IDLE_SPARK_CORRECTION_H

#include "openj7/types.h"

typedef struct openj7_idle_spark_calibration {
    uint8_t deadband;
    uint8_t normal_scale;
    uint8_t alternate_scale;
    uint8_t lower_limit_bits;
    uint8_t upper_limit;
} openj7_idle_spark_calibration;

uint8_t openj7_idle_spark_correction(uint8_t input_delta_bits,
    uint8_t use_alternate_scale,
    const openj7_idle_spark_calibration *calibration);

#endif
