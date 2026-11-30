#include "openj7/idle_spark_correction.h"

#include "openj7/math_primitives.h"

uint8_t openj7_idle_spark_correction(uint8_t input_delta_bits,
    uint8_t use_alternate_scale,
    const openj7_idle_spark_calibration *calibration)
{
    uint8_t scale;
    uint16_t signed_delta;
    uint16_t scaled_bits;
    uint8_t correction_bits;

    if (calibration == 0) {
        return 0U;
    }

    if (openj7_abs_signed_byte_bits(input_delta_bits) < calibration->deadband) {
        input_delta_bits = 0U;
    }

    signed_delta = (input_delta_bits & 0x80U) != 0U
        ? (uint16_t)(0xFF00U | input_delta_bits)
        : (uint16_t)input_delta_bits;
    signed_delta = (uint16_t)(signed_delta * 8U);
    scale = use_alternate_scale != 0U
        ? calibration->alternate_scale
        : calibration->normal_scale;
    scaled_bits = openj7_multiply_i16_bits_u8_q8(signed_delta, scale);
    correction_bits = openj7_saturate_i16_to_i8_bits(scaled_bits);

    return openj7_clamp_signed_byte_bits(correction_bits,
        calibration->lower_limit_bits, calibration->upper_limit);
}
