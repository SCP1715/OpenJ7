#include "openj7/ignition_map_selection.h"

#include <assert.h>

int main(void)
{
    for (unsigned int profile = 0U; profile <= 0xFFU; ++profile) {
        for (unsigned int pressure_mode = 0U; pressure_mode <= 1U;
            ++pressure_mode) {
            uint8_t special = (uint8_t)(pressure_mode != 0U
                ? profile == 0x12U : profile == 0x05U);
            uint16_t address = pressure_mode != 0U
                ? (special != 0U ? 0xFE32U : 0x6AC8U)
                : (special != 0U ? 0xFE32U : 0x6DC8U);
            openj7_ignition_map_selection selection =
                openj7_select_ignition_map((uint8_t)pressure_mode,
                    (uint8_t)profile);
            assert(selection.table_address == address);
            assert(selection.uses_windowed_reader == special);
        }
    }

    for (unsigned int map_value = 0U; map_value <= 0xFFU; ++map_value) {
        for (unsigned int reference = 0U; reference <= 0xFFU; ++reference) {
            for (unsigned int subtract = 0U; subtract <= 1U; ++subtract) {
                uint8_t expected = subtract != 0U
                    ? (uint8_t)(map_value - reference)
                    : (uint8_t)map_value;
                assert(openj7_apply_ignition_map_correction((uint8_t)map_value,
                    (uint8_t)reference, (uint8_t)subtract) == expected);
            }
        }
    }

    for (unsigned int map_value = 0U; map_value <= 0xFFU; ++map_value) {
        for (unsigned int reference = 0U; reference <= 0xFFU; ++reference) {
            for (unsigned int state_flag_a = 0U; state_flag_a <= 1U; ++state_flag_a) {
                for (unsigned int state_flag_b = 0U; state_flag_b <= 0xFFU;
                    ++state_flag_b) {
                    uint8_t expected = state_flag_a != 0U || state_flag_b == 0U
                        ? (uint8_t)(map_value - reference)
                        : (uint8_t)map_value;
                    assert(openj7_apply_ignition_correction_from_flags(
                        (uint8_t)map_value, (uint8_t)reference,
                        (uint8_t)state_flag_a, (uint8_t)state_flag_b) == expected);
                }
            }
        }
    }
    return 0;
}
