#include "openj7/q8_setpoint_blend.h"

#include "openj7/math_primitives.h"

uint16_t openj7_blend_capped_q8(uint8_t map_contribution,
    uint8_t mode_base, uint8_t upper_limit, uint8_t scale,
    uint16_t previous_q8)
{
    uint8_t target = (uint8_t)(map_contribution + mode_base);
    uint8_t inverse_scale = (uint8_t)(0U - (uint16_t)scale);
    uint16_t retained_q8;
    uint16_t target_q8;

    if (target > upper_limit) {
        target = upper_limit;
    }

    retained_q8 = openj7_multiply_u16_u8_q8(previous_q8, inverse_scale);
    target_q8 = (uint16_t)((uint16_t)target * scale);
    return (uint16_t)(retained_q8 + target_q8);
}
