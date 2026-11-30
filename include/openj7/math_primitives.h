#ifndef OPENJ7_MATH_PRIMITIVES_H
#define OPENJ7_MATH_PRIMITIVES_H

#include "openj7/types.h"

uint16_t openj7_add_u16_wrapping(uint16_t left, uint16_t right);
uint16_t openj7_subtract_u16_wrapping(uint16_t left, uint16_t right);
uint16_t openj7_double_u16_saturating(uint16_t value);
uint16_t openj7_shift_u16_right_one(uint16_t value);
uint8_t openj7_shift_u8_right_three(uint8_t value);
uint8_t openj7_abs_signed_byte_bits(uint8_t twos_complement_value);
uint8_t openj7_saturate_i16_to_i8_bits(uint16_t twos_complement_value);
uint8_t openj7_clamp_u8(uint8_t value, uint8_t lower_bound,
    uint8_t upper_bound);
uint8_t openj7_clamp_signed_byte_bits(uint8_t value,
    uint8_t lower_bound_bits, uint8_t upper_bound_bits);
uint16_t openj7_min_u16(uint16_t left, uint16_t right);
uint16_t openj7_max_u16(uint16_t left, uint16_t right);
uint16_t openj7_negate_u16_wrapping(uint16_t value);
uint16_t openj7_multiply_u16_u8_q8(uint16_t value, uint8_t factor);
uint16_t openj7_multiply_i16_bits_u8_q8(uint16_t twos_complement_value,
    uint8_t factor);
uint16_t openj7_scale_event_interval(uint16_t base_interval,
    uint8_t q7_correction);
uint8_t openj7_blend_byte_delta_floor(uint8_t start, uint8_t end,
    uint8_t factor);

#endif
