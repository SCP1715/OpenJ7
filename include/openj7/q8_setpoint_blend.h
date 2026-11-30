#ifndef OPENJ7_Q8_SETPOINT_BLEND_H
#define OPENJ7_Q8_SETPOINT_BLEND_H

#include "openj7/types.h"

uint16_t openj7_blend_capped_q8(uint8_t map_contribution,
    uint8_t mode_base, uint8_t upper_limit, uint8_t scale,
    uint16_t previous_q8);

#endif
