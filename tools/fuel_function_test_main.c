#include "fuel.h"

#define FUEL_TEST_VECTOR_COUNT 6u
#define FUEL_TEST_INPUT_SIZE 132u
#define FUEL_TEST_OUTPUT_SIZE 79u

__xdata __at (0xE000) volatile uint8_t fuel_test_inputs[FUEL_TEST_INPUT_SIZE];
__xdata __at (0xE100) volatile uint8_t fuel_test_outputs[FUEL_TEST_OUTPUT_SIZE];

uint16_t HAL_Timer2_Get(void)
{
    return 0u;
}

void main(void)
{
    uint8_t i;

    for (i = 0u; i < FUEL_TEST_VECTOR_COUNT; ++i) {
        uint16_t offset = (uint16_t)i * (uint16_t)sizeof(Fuel_Source_Inputs);
        Fuel_Set_Source_Inputs(
            (const volatile __xdata Fuel_Source_Inputs *)&fuel_test_inputs[offset]);
        Fuel_Calculate();
        fuel_test_outputs[(uint16_t)i * 13u] =
            (uint8_t)g_fuel_combined_fill;
        fuel_test_outputs[(uint16_t)i * 13u + 1u] =
            (uint8_t)(g_fuel_combined_fill >> 8);
        fuel_test_outputs[(uint16_t)i * 13u + 2u] =
            (uint8_t)g_fuel_filtered_fill;
        fuel_test_outputs[(uint16_t)i * 13u + 3u] =
            (uint8_t)(g_fuel_filtered_fill >> 8);
        fuel_test_outputs[(uint16_t)i * 13u + 4u] = g_fuel_throttle_factor;
        fuel_test_outputs[(uint16_t)i * 13u + 5u] = g_fuel_pressure_factor;
        fuel_test_outputs[(uint16_t)i * 13u + 6u] =
            g_fuel_temperature_fraction;
        fuel_test_outputs[(uint16_t)i * 13u + 7u] = g_fuel_temperature_state;
        fuel_test_outputs[(uint16_t)i * 13u + 8u] = g_fuel_temperature_factor;
        fuel_test_outputs[(uint16_t)i * 13u + 9u] = g_fuel_calculation_valid;
        fuel_test_outputs[(uint16_t)i * 13u + 10u] =
            (uint8_t)g_fuel_derived_fill;
        fuel_test_outputs[(uint16_t)i * 13u + 11u] =
            (uint8_t)(g_fuel_derived_fill >> 8);
        fuel_test_outputs[(uint16_t)i * 13u + 12u] = g_fuel_output_byte;
    }

    fuel_test_outputs[FUEL_TEST_VECTOR_COUNT * 13u] = 0xA5u;
    for (;;) {
    }
}
