#include "openj7/pressure_axis_coordinate.h"

#include <assert.h>
#include <stdint.h>

static uint8_t reference_coordinate(uint16_t pressure, uint16_t origin,
    uint8_t scale)
{
    uint16_t delta = pressure >= origin
        ? (uint16_t)(pressure - origin) : 0U;
    uint32_t product = ((uint32_t)(delta / 8U) * scale) >> 8;
    return product >= 0xF0U ? 0xF0U : (uint8_t)product;
}

int main(void)
{
    assert(openj7_pressure_axis_coordinate(99U, 100U, 12U) == 0U);
    assert(openj7_pressure_axis_coordinate(100U, 100U, 255U) == 0U);
    assert(openj7_pressure_axis_coordinate(108U, 100U, 255U) == 0U);
    assert(openj7_pressure_axis_coordinate(100U + 8U * 15U, 100U,
        255U) == 14U);
    assert(openj7_pressure_axis_coordinate(100U + 8U * 256U, 100U,
        255U) == 0xF0U);

    /* Source vector for the shared DAD/GBC Q8 axis quantizer. */
    assert(openj7_pressure_axis_coordinate(0x00AFU, 0x00AFU, 0xC3U)
        == 0U);
    assert(openj7_pressure_axis_coordinate(0x00B6U, 0x00AFU, 0xC3U)
        == 0U);
    assert(openj7_pressure_axis_coordinate(0x00BFU, 0x00AFU, 0xC3U)
        == 1U);
    assert(openj7_pressure_axis_coordinate(
        (uint16_t)(0x00AFU + 8U * 315U), 0x00AFU, 0xC3U) == 239U);
    assert(openj7_pressure_axis_coordinate(
        (uint16_t)(0x00AFU + 8U * 316U), 0x00AFU, 0xC3U) == 0xF0U);
    assert(openj7_pressure_axis_coordinate(0xFFFFU, 0U, 255U) == 0xF0U);

    for (uint32_t delta = 0U; delta <= 0xFFFFU; ++delta) {
        for (uint32_t scale = 0U; scale <= 0xFFU; ++scale) {
            uint8_t actual = openj7_pressure_axis_coordinate(
                (uint16_t)delta, 0U, (uint8_t)scale);
            assert(actual == reference_coordinate((uint16_t)delta, 0U,
                (uint8_t)scale));
        }
    }
    assert(openj7_pressure_axis_coordinate(0xFFFFU, 0xFFFFU, 255U)
        == reference_coordinate(0xFFFFU, 0xFFFFU, 255U));
    assert(openj7_pressure_axis_coordinate(0xFFFFU, 0x8000U, 255U)
        == reference_coordinate(0xFFFFU, 0x8000U, 255U));
    assert(openj7_pressure_axis_coordinate(0x8000U, 0xFFFFU, 255U)
        == reference_coordinate(0x8000U, 0xFFFFU, 255U));
    return 0;
}
