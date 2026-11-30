#include "openj7/idle_spark_correction.h"

#include <assert.h>

static int32_t floor_divide_by_256(int32_t value)
{
    return value < 0 ? -(((-value) + 255L) / 256L) : value / 256L;
}

int main(void)
{
    openj7_idle_spark_calibration calibration = {
        10U, 128U, 64U, 0xE2U, 25U
    };
    const openj7_idle_spark_calibration unrestricted = {
        0U, 255U, 1U, 0x80U, 0x7FU
    };
    const openj7_idle_spark_calibration bounded = {
        0U, 255U, 255U, 0xE2U, 25U
    };
    /* Raw J7ESA v0.4.9 bytes at 0x6093..0x6097. */
    const openj7_idle_spark_calibration reference_calibration = {
        0x03U, 0x2BU, 0x49U, 0xFCU, 0x14U
    };

    assert(openj7_idle_spark_correction(5U, 0U, &calibration) == 0U);
    assert(openj7_idle_spark_correction(0xFBU, 0U, &calibration) == 0U);
    assert(openj7_idle_spark_correction(10U, 0U, &calibration) == 25U);
    assert(openj7_idle_spark_correction(0xF6U, 0U, &calibration) == 0xE2U);
    assert(openj7_idle_spark_correction(10U, 1U, &calibration) == 20U);
    assert(openj7_idle_spark_correction(10U, 0U, &unrestricted) == 79U);
    assert(openj7_idle_spark_correction(0xF6U, 0U, &unrestricted) == 0xB0U);
    assert(openj7_idle_spark_correction(10U, 0U, &bounded) == 25U);
    assert(openj7_idle_spark_correction(0xF6U, 0U, &bounded) == 0xE2U);
    assert(openj7_idle_spark_correction(0xFFU, 1U, &unrestricted) == 0xFFU);
    assert(openj7_idle_spark_correction(2U, 0U,
        &reference_calibration) == 0U);
    assert(openj7_idle_spark_correction(3U, 0U,
        &reference_calibration) == 4U);
    assert(openj7_idle_spark_correction(0xFDU, 0U,
        &reference_calibration) == 0xFCU);
    assert(openj7_idle_spark_correction(3U, 1U,
        &reference_calibration) == 6U);
    assert(openj7_idle_spark_correction(20U, 0U,
        &reference_calibration) == 20U);
    assert(openj7_idle_spark_correction(0U, 0U, 0) == 0U);

    calibration.deadband = 100U;
    calibration.lower_limit_bits = 0x80U;
    calibration.upper_limit = 0x7FU;
    for (unsigned int input = 0U; input <= 0xFFU; ++input) {
        int32_t signed_input = (input & 0x80U) != 0U
            ? (int32_t)input - 256L
            : (int32_t)input;
        int32_t magnitude = signed_input < 0 ? -signed_input : signed_input;
        for (unsigned int scale = 0U; scale <= 0xFFU; ++scale) {
            int32_t corrected = 0L;
            uint8_t expected;
            calibration.normal_scale = (uint8_t)scale;
            if (magnitude >= calibration.deadband) {
                corrected = floor_divide_by_256(
                    signed_input * 8L * (int32_t)scale);
            }
            if (corrected > 127L) {
                corrected = 127L;
            } else if (corrected < -128L) {
                corrected = -128L;
            }
            expected = (uint8_t)corrected;
            assert(openj7_idle_spark_correction((uint8_t)input, 0U,
                &calibration) == expected);
        }
    }
    return 0;
}
