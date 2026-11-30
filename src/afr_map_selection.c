#include "openj7/air_fuel_map_selection.h"

openj7_air_fuel_map_selection openj7_select_air_fuel_map(uint8_t pressure_mode,
    uint8_t profile_code)
{
    openj7_air_fuel_map_selection selection;

    if (pressure_mode != 0U) {
        selection.table_address = profile_code == 0x11U ? 0xFE32U : 0x83BAU;
        selection.uses_windowed_reader = profile_code == 0x11U ? 1U : 0U;
        return selection;
    }

    selection.table_address = profile_code == 0x08U ? 0xFE32U : 0x6953U;
    selection.uses_windowed_reader = profile_code == 0x08U ? 1U : 0U;
    return selection;
}
