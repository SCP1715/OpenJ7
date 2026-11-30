#include "openj7/math_primitives.h"

#include <assert.h>
#include <stdint.h>

int main(void)
{
    assert(openj7_add_u16_wrapping(0xFFFFU, 1U) == 0U);
    assert(openj7_add_u16_wrapping(0x1234U, 0x4321U) == 0x5555U);
    assert(openj7_subtract_u16_wrapping(0U, 1U) == 0xFFFFU);
    assert(openj7_subtract_u16_wrapping(0x5555U, 0x1234U) == 0x4321U);

    assert(openj7_double_u16_saturating(0U) == 0U);
    assert(openj7_double_u16_saturating(0x7FFFU) == 0xFFFEU);
    assert(openj7_double_u16_saturating(0x8000U) == 0xFFFFU);
    assert(openj7_double_u16_saturating(0xFFFFU) == 0xFFFFU);
    assert(openj7_shift_u16_right_one(0U) == 0U);
    assert(openj7_shift_u16_right_one(0xFFFFU) == 0x7FFFU);
    for (unsigned int value = 0U; value <= 0xFFFFU; ++value) {
        uint16_t expected_double = value > 0x7FFFU
            ? 0xFFFFU : (uint16_t)(value * 2U);
        assert(openj7_double_u16_saturating((uint16_t)value)
            == expected_double);
        assert(openj7_shift_u16_right_one((uint16_t)value)
            == (uint16_t)(value >> 1));
    }
    for (unsigned int value = 0U; value <= 0xFFU; ++value) {
        assert(openj7_shift_u8_right_three((uint8_t)value)
            == (uint8_t)(value / 8U));
    }

    assert(openj7_abs_signed_byte_bits(0U) == 0U);
    assert(openj7_abs_signed_byte_bits(0x7FU) == 0x7FU);
    assert(openj7_abs_signed_byte_bits(0x80U) == 0x80U);
    assert(openj7_abs_signed_byte_bits(0xFFU) == 1U);

    for (unsigned int bits = 0U; bits <= 0xFFFFU; ++bits) {
        int32_t signed_value = (bits & 0x8000U) != 0U
            ? (int32_t)bits - 65536L
            : (int32_t)bits;
        uint8_t expected = signed_value > 127L ? 0x7FU
            : (signed_value < -128L ? 0x80U : (uint8_t)bits);
        assert(openj7_saturate_i16_to_i8_bits((uint16_t)bits) == expected);
    }

    assert(openj7_clamp_u8(5U, 10U, 20U) == 10U);
    assert(openj7_clamp_u8(10U, 10U, 20U) == 10U);
    assert(openj7_clamp_u8(15U, 10U, 20U) == 15U);
    assert(openj7_clamp_u8(20U, 10U, 20U) == 20U);
    assert(openj7_clamp_u8(25U, 10U, 20U) == 20U);
    assert(openj7_clamp_signed_byte_bits(0xECU, 0xF6U, 10U) == 0xF6U);
    assert(openj7_clamp_signed_byte_bits(0xFBU, 0xF6U, 10U) == 0xFBU);
    assert(openj7_clamp_signed_byte_bits(10U, 0xF6U, 10U) == 10U);
    assert(openj7_clamp_signed_byte_bits(11U, 0xF6U, 10U) == 10U);
    assert(openj7_min_u16(0U, 0xFFFFU) == 0U);
    assert(openj7_min_u16(0x1234U, 0x4321U) == 0x1234U);
    assert(openj7_max_u16(0U, 0xFFFFU) == 0xFFFFU);
    assert(openj7_max_u16(0x1234U, 0x4321U) == 0x4321U);
    assert(openj7_negate_u16_wrapping(0U) == 0U);
    assert(openj7_negate_u16_wrapping(1U) == 0xFFFFU);
    assert(openj7_negate_u16_wrapping(0x8000U) == 0x8000U);
    assert(openj7_negate_u16_wrapping(0xFFFFU) == 1U);

    assert(openj7_multiply_u16_u8_q8(0xFFFFU, 0xFFU) == 0xFEFFU);
    assert(openj7_multiply_u16_u8_q8(0U, 0xFFU) == 0U);
    assert(openj7_scale_event_interval(0U, 0x80U) == 0U);
    assert(openj7_scale_event_interval(1U, 0x80U) == 1U);
    assert(openj7_scale_event_interval(0x7FFFU, 0x80U) == 0x7FFFU);
    assert(openj7_scale_event_interval(0x8000U, 0x80U) == 0x7FFFU);
    assert(openj7_scale_event_interval(0xFFFFU, 0x80U) == 0x7FFFU);
    assert(openj7_scale_event_interval(0x1234U, 0x00U) == 0U);
    assert(openj7_scale_event_interval(0x1234U, 0xFFU)
        == (uint16_t)(((uint32_t)0x2468U * 0xFFU) >> 8));
    assert(openj7_multiply_i16_bits_u8_q8(0x0001U, 0xFFU) == 0U);
    assert(openj7_multiply_i16_bits_u8_q8(0x7FFFU, 0xFFU) == 0x7F7FU);
    assert(openj7_multiply_i16_bits_u8_q8(0x8000U, 0xFFU) == 0x8080U);
    assert(openj7_multiply_i16_bits_u8_q8(0xFFFFU, 0xFFU) == 0xFFFFU);
    for (unsigned int value = 0U; value <= 0xFFFFU; ++value) {
        int32_t signed_value = (value & 0x8000U) != 0U
            ? (int32_t)value - 65536L : (int32_t)value;
        for (unsigned int factor = 0U; factor <= 0xFFU; ++factor) {
            uint16_t unsigned_expected = (uint16_t)(
                ((uint32_t)value * factor) >> 8);
            int32_t product = signed_value * (int32_t)factor;
            int32_t signed_expected = product < 0
                ? -(((-product) + 255L) / 256L) : product / 256L;
            assert(openj7_multiply_u16_u8_q8((uint16_t)value,
                (uint8_t)factor) == unsigned_expected);
            {
                uint16_t doubled = value > 0x7FFFU
                    ? 0xFFFFU : (uint16_t)(value * 2U);
                uint16_t expected_period = (uint16_t)(
                    ((uint32_t)doubled * factor) >> 8);

                assert(openj7_scale_event_interval((uint16_t)value,
                    (uint8_t)factor) == expected_period);
            }
            assert(openj7_multiply_i16_bits_u8_q8((uint16_t)value,
                (uint8_t)factor) == (uint16_t)signed_expected);
        }
    }

    for (unsigned int start = 0U; start <= 0xFFU; ++start) {
        for (unsigned int end = 0U; end <= 0xFFU; ++end) {
            for (unsigned int factor = 0U; factor <= 0xFFU; ++factor) {
                unsigned int delta = start <= end
                    ? end - start : start - end;
                unsigned int contribution = (delta * factor) >> 8;
                uint8_t expected = start <= end
                    ? (uint8_t)(start + contribution)
                    : (uint8_t)(start - contribution);
                assert(openj7_blend_byte_delta_floor((uint8_t)start,
                    (uint8_t)end, (uint8_t)factor) == expected);
            }
        }
    }
    return 0;
}
