#ifndef OPENJ7_IGNITION_GEAR_CORRECTION_H
#define OPENJ7_IGNITION_GEAR_CORRECTION_H

#include "openj7/types.h"

#define OPENJ7_IGNITION_GEAR_INDEX(index, count) \
    ((uint8_t)(((count) == 0u) ? 0u : ((index) < (count) \
        ? (index) : ((count) - 1u))))

#define OPENJ7_APPLY_IGNITION_GEAR_CORRECTION(raw_angle, correction, result) \
    do { \
        signed int openj7_gear_correction_value = \
            (signed char)(raw_angle) + (signed char)(correction); \
        if (openj7_gear_correction_value < -128) { \
            (result) = 0x80u; \
        } else if (openj7_gear_correction_value > 127) { \
            (result) = 0x7Fu; \
        } else { \
            (result) = (uint8_t)(signed char)openj7_gear_correction_value; \
        } \
    } while (0)

#endif
