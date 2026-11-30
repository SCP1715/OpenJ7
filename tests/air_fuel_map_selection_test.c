#include "openj7/air_fuel_map_selection.h"

#include <assert.h>

int main(void)
{
    openj7_air_fuel_map_selection selection;

    selection = openj7_select_air_fuel_map(1U, 0x11U);
    assert(selection.table_address == 0xFE32U);
    assert(selection.uses_windowed_reader == 1U);
    selection = openj7_select_air_fuel_map(1U, 0x10U);
    assert(selection.table_address == 0x83BAU);
    assert(selection.uses_windowed_reader == 0U);
    selection = openj7_select_air_fuel_map(0U, 0x08U);
    assert(selection.table_address == 0xFE32U);
    assert(selection.uses_windowed_reader == 1U);
    selection = openj7_select_air_fuel_map(0U, 0x09U);
    assert(selection.table_address == 0x6953U);
    assert(selection.uses_windowed_reader == 0U);

    for (unsigned int profile = 0U; profile <= 0xFFU; ++profile) {
        for (unsigned int pressure_mode = 0U; pressure_mode <= 1U;
            ++pressure_mode) {
            uint8_t special = (uint8_t)(pressure_mode != 0U
                ? profile == 0x11U : profile == 0x08U);
            uint16_t address = pressure_mode != 0U
                ? (special != 0U ? 0xFE32U : 0x83BAU)
                : (special != 0U ? 0xFE32U : 0x6953U);
            selection = openj7_select_air_fuel_map((uint8_t)pressure_mode,
                (uint8_t)profile);
            assert(selection.table_address == address);
            assert(selection.uses_windowed_reader == special);
        }
    }
    return 0;
}
