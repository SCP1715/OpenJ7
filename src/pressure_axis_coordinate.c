#include "openj7/pressure_axis_coordinate.h"

uint8_t openj7_pressure_axis_coordinate(uint16_t scaled_pressure,
    uint16_t axis_origin, uint8_t coordinate_scale)
{
    uint16_t delta;
    uint16_t shifted;
    uint16_t product;

    if (scaled_pressure < axis_origin) {
        return 0U;
    }

    delta = (uint16_t)(scaled_pressure - axis_origin);
    shifted = (uint16_t)(delta >> 3);
    product = (uint16_t)((uint32_t)shifted * coordinate_scale);

    if (product >= 0x00F0U) {
        return 0xF0U;
    }
    return (uint8_t)product;
}
