#include "openj7/math_primitives.h"

uint16_t openj7_add_u16_wrapping(uint16_t left, uint16_t right)
{
    return (uint16_t)(left + right);
}

uint16_t openj7_subtract_u16_wrapping(uint16_t left, uint16_t right)
{
    return (uint16_t)(left - right);
}

uint16_t openj7_double_u16_saturating(uint16_t value)
{
    if (value > 0x7FFFU) {
        return 0xFFFFU;
    }
    return (uint16_t)(value * 2U);
}

uint16_t openj7_shift_u16_right_one(uint16_t value)
{
    return (uint16_t)(value >> 1);
}

uint8_t openj7_shift_u8_right_three(uint8_t value)
{
    return (uint8_t)(value >> 3);
}

uint8_t openj7_abs_signed_byte_bits(uint8_t twos_complement_value)
{
    if ((twos_complement_value & 0x80U) != 0U) {
        return (uint8_t)(~twos_complement_value + 1U);
    }
    return twos_complement_value;
}

uint8_t openj7_saturate_i16_to_i8_bits(uint16_t twos_complement_value)
{
    if (twos_complement_value <= 0x007FU) {
        return (uint8_t)twos_complement_value;
    }
    if (twos_complement_value >= 0xFF80U) {
        return (uint8_t)twos_complement_value;
    }
    return (twos_complement_value & 0x8000U) != 0U ? 0x80U : 0x7FU;
}

uint8_t openj7_clamp_u8(uint8_t value, uint8_t lower_bound,
    uint8_t upper_bound)
{
    if (value < lower_bound) {
        return lower_bound;
    }
    return value >= upper_bound ? upper_bound : value;
}

uint8_t openj7_clamp_signed_byte_bits(uint8_t value, uint8_t lower_bound_bits,
    uint8_t upper_bound)
{
    if ((value & 0x80U) != 0U) {
        return value < lower_bound_bits ? lower_bound_bits : value;
    }
    return value >= upper_bound ? upper_bound : value;
}

uint16_t openj7_min_u16(uint16_t left, uint16_t right)
{
    return left < right ? left : right;
}

uint16_t openj7_max_u16(uint16_t left, uint16_t right)
{
    return left > right ? left : right;
}

uint16_t openj7_negate_u16_wrapping(uint16_t value)
{
    return (uint16_t)(0U - value);
}

uint16_t openj7_multiply_u16_u8_q8(uint16_t value, uint8_t factor)
{
    uint32_t product = (uint32_t)value * factor;
    return (uint16_t)(product >> 8);
}

uint16_t openj7_scale_event_interval(uint16_t base_interval,
    uint8_t q7_correction)
{
    uint16_t doubled = openj7_double_u16_saturating(base_interval);

    return openj7_multiply_u16_u8_q8(doubled, q7_correction);
}

uint16_t openj7_multiply_i16_bits_u8_q8(uint16_t twos_complement_value,
    uint8_t factor)
{
    int32_t value = (twos_complement_value & 0x8000U) != 0U
        ? (int32_t)twos_complement_value - 65536L
        : (int32_t)twos_complement_value;
    int32_t product = value * factor;
    int32_t scaled = product < 0
        ? -(((-product) + 255L) / 256L)
        : product / 256L;

    return (uint16_t)scaled;
}

uint8_t openj7_blend_byte_delta_floor(uint8_t start, uint8_t end,
    uint8_t factor)
{
    uint16_t delta;
    uint8_t contribution;

    if (end >= start) {
        delta = (uint16_t)(end - start);
        contribution = (uint8_t)(((uint16_t)(delta * factor)) >> 8);
        return (uint8_t)(start + contribution);
    }

    delta = (uint16_t)(start - end);
    contribution = (uint8_t)(((uint16_t)(delta * factor)) >> 8);
    return (uint8_t)(start - contribution);
}
