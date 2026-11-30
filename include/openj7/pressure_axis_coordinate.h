#ifndef OPENJ7_PRESSURE_AXIS_COORDINATE_H
#define OPENJ7_PRESSURE_AXIS_COORDINATE_H

#include "openj7/types.h"

/* Converts a scaled pressure reading into a packed table coordinate. */
uint8_t openj7_pressure_axis_coordinate(uint16_t scaled_pressure,
    uint16_t axis_origin, uint8_t coordinate_scale);

#endif
