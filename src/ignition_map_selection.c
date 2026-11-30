#include "openj7/ignition_map_selection.h"

openj7_ignition_map_selection openj7_select_ignition_map(
    uint8_t pressure_mode, uint8_t profile_code)
{
    openj7_ignition_map_selection selection;

    if (pressure_mode != 0U) {
        selection.table_address = profile_code == 0x12U ? 0xFE32U : 0x6AC8U;
        selection.uses_windowed_reader = profile_code == 0x12U ? 1U : 0U;
        return selection;
    }

    selection.table_address = profile_code == 0x05U ? 0xFE32U : 0x6DC8U;
    selection.uses_windowed_reader = profile_code == 0x05U ? 1U : 0U;
    return selection;
}

uint8_t openj7_apply_ignition_map_correction(uint8_t map_value,
    uint8_t correction_reference, uint8_t subtract_reference)
{
    if (subtract_reference != 0U) {
        return (uint8_t)(map_value - correction_reference);
    }
    return map_value;
}

uint8_t openj7_apply_ignition_correction_from_flags(uint8_t map_value,
    uint8_t correction_reference, uint8_t state_flag_a, uint8_t state_flag_b)
{
    uint8_t subtract_reference = (uint8_t)(state_flag_a != 0U || state_flag_b == 0U);
    return openj7_apply_ignition_map_correction(map_value, correction_reference,
        subtract_reference);
}
