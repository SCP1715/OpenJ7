#include "openj7/pressure_axis_coordinate.h"

uint8_t openj7_pressure_axis_coordinate(uint16_t scaled_pressure,
    uint16_t axis_origin, uint8_t coordinate_scale)
{
    uint16_t delta;
    uint16_t shifted;
    uint16_t integral;
    uint16_t product;
    uint8_t shifted_high;

    if (scaled_pressure < axis_origin) {
        return 0U;
    }

    delta = (uint16_t)(scaled_pressure - axis_origin);
    shifted = (uint16_t)(delta >> 3);
    shifted_high = (uint8_t)(shifted >> 8);
    integral = (uint16_t)shifted_high * coordinate_scale;
    /* До ограничения максимум равен (8191 * 255) >> 8 = 8159. */
    /* Разложение сохраняет Q8-округление без 32-битного умножения. */
    product = (uint16_t)(integral
        + (((uint16_t)(uint8_t)shifted * coordinate_scale) >> 8));

    return product >= 0x00F0U ? 0xF0U : (uint8_t)product;
}
