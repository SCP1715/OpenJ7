#include "ignition.h"

#define IGNITION_TEST_VECTOR_COUNT 6u
#define IGNITION_TEST_INPUT_SIZE 66u

__xdata __at (0xE000) volatile uint8_t ignition_test_inputs[IGNITION_TEST_INPUT_SIZE];
__xdata __at (0xE100) volatile uint8_t ignition_test_outputs[13];

extern __xdata uint8_t ignition_probe_d62;

void main(void)
{
    uint8_t i;

    for (i = 0u; i < IGNITION_TEST_VECTOR_COUNT; ++i) {
        uint8_t offset = (uint8_t)(i * 11u);
        Ignition_Set_Source_Inputs(ignition_test_inputs[offset],
            ignition_test_inputs[offset + 1u],
            ignition_test_inputs[offset + 2u],
            ignition_test_inputs[offset + 3u],
            ignition_test_inputs[offset + 4u],
            ignition_test_inputs[offset + 5u],
            ignition_test_inputs[offset + 6u],
            ignition_test_inputs[offset + 7u]);
        Ignition_Set_Temperature_Inputs(ignition_test_inputs[offset + 8u],
            ignition_test_inputs[offset + 9u],
            ignition_test_inputs[offset + 10u]);
        Ignition_Calculate();
        ignition_test_outputs[i * 2u] = g_ignition_correction_f802;
        ignition_test_outputs[i * 2u + 1u] = ignition_probe_d62;
    }

    ignition_test_outputs[IGNITION_TEST_VECTOR_COUNT * 2u] = 0xA5u;
    for (;;) {
    }
}
