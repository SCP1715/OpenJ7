#ifndef OPENJ7_BYTE_INTERPOLATION_H
#define OPENJ7_BYTE_INTERPOLATION_H

#include "openj7/types.h"

/* Interpolates two unsigned bytes using the runtime's directional rounding. */
uint8_t openj7_interpolate_byte_pair(uint8_t lower, uint8_t upper,
    uint8_t fraction);

/* Interpolates a pair by weighted sum and truncates the result downward. */
uint8_t openj7_interpolate_byte_pair_floor(uint8_t lower, uint8_t upper,
    uint8_t fraction);

#endif
