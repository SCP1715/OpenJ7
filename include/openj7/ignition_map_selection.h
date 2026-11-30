#ifndef OPENJ7_IGNITION_MAP_SELECTION_H
#define OPENJ7_IGNITION_MAP_SELECTION_H

#include "openj7/types.h"

typedef struct openj7_ignition_map_selection {
    uint16_t table_address;
    uint8_t uses_windowed_reader;
} openj7_ignition_map_selection;

openj7_ignition_map_selection openj7_select_ignition_map(
    uint8_t pressure_mode, uint8_t profile_code);
uint8_t openj7_apply_ignition_map_correction(uint8_t map_value,
    uint8_t correction_reference, uint8_t subtract_reference);
uint8_t openj7_apply_ignition_correction_from_flags(uint8_t map_value,
    uint8_t correction_reference, uint8_t state_flag_a, uint8_t state_flag_b);

#endif
