#include "calibration.h"

#define MAP_READER_CASE_COUNT 114u

__xdata __at (0xE000) volatile uint8_t map_reader_inputs[342];
__xdata __at (0xE200) volatile uint8_t map_reader_outputs[343];

static Calibration_Map_Ptr select_map(uint8_t map_id)
{
    switch (map_id) {
    case 0u: return Map_BCN_Throttle_16x16;
    case 1u: return Map_BCN_Pressure_16x16;
    case 2u: return Map_Additive_Throttle_16x16;
    case 3u: return Map_PCN_Throttle_16x16;
    case 4u: return Map_PCN_Pressure_16x16;
    case 5u: return Map_PCN_Throttle_32x16;
    case 6u: return Map_PCN_Pressure_32x32;
    case 7u: return Map_Fuel_Temperature_Coolant_39;
    case 8u: return (Calibration_Map_Ptr)Map_Ignition_Throttle_16x16;
    case 9u: return (Calibration_Map_Ptr)Map_Ignition_Pressure_16x16;
    case 10u: return (Calibration_Map_Ptr)Map_Ignition_Emergency_16x16;
    case 11u: return (Calibration_Map_Ptr)Map_Ignition_Temperature_Coolant_39;
    case 12u: return (Calibration_Map_Ptr)Map_Ignition_Temperature_Air_39;
    case 13u: return Map_Target_AFR_Throttle_16x16;
    case 14u: return Map_Target_AFR_Pressure_16x16;
    case 15u: return Map_Fuel_Temperature_Throttle_Select_16x16;
    case 16u: return Map_Fuel_Coolant_Correction_39;
    case 17u: return Map_Fuel_Temperature_Pressure_Select_16x16;
    case 18u: return Map_Fuel_Coolant_Charge_Correction_39;
    default: return 0;
    }
}

void main(void)
{
    uint8_t i;

    for (i = 0u; i < MAP_READER_CASE_COUNT; ++i) {
        uint16_t input_offset = (uint16_t)i * 3u;
        uint16_t output_offset = (uint16_t)i * 3u;
        uint8_t map_id = map_reader_inputs[input_offset];
        uint8_t x = map_reader_inputs[input_offset + 1u];
        uint8_t y = map_reader_inputs[input_offset + 2u];
        uint8_t mode = map_id == 5u ? 1u :
            (map_id == 6u ? 2u :
                ((map_id == 7u || map_id == 16u || map_id == 18u
                    || (map_id >= 11u && map_id <= 12u))
                    ? 3u : 0u));
        Calibration_Map_Ptr map = select_map(map_id);
        uint16_t result = 0u;
        uint8_t valid = 0u;

        if (mode == 0u) {
            valid = Calibration_Map16_WeightedSum(map, x, y, &result);
        } else if (mode == 1u) {
            valid = Calibration_Map32x16_WeightedSum(map, x, y, &result);
        } else if (mode == 2u) {
            valid = Calibration_Map32x32_WeightedSum(map, x, y, &result);
        } else {
            uint8_t value = 0u;
            valid = Calibration_Linear_Sample(map, 39u, x, y, &value);
            result = value;
        }

        map_reader_outputs[output_offset] = valid;
        map_reader_outputs[output_offset + 1u] = (uint8_t)(result >> 8);
        map_reader_outputs[output_offset + 2u] = (uint8_t)result;
    }

    map_reader_outputs[MAP_READER_CASE_COUNT * 3u] = 0xA5u;
    for (;;) {
    }
}
