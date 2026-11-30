#ifndef OPENJ7_AIR_FUEL_MAP_SELECTION_H
#define OPENJ7_AIR_FUEL_MAP_SELECTION_H

#include "openj7/types.h"

typedef struct openj7_air_fuel_map_selection {
    uint16_t table_address;
    uint8_t uses_windowed_reader;
} openj7_air_fuel_map_selection;

openj7_air_fuel_map_selection openj7_select_air_fuel_map(
    uint8_t pressure_mode, uint8_t profile_code);

#endif
