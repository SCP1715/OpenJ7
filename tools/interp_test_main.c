#include "calibration.h"

#if defined(__SDCC)
__xdata __at (0xE000) volatile uint8_t g_interp_test_inputs[20];
__xdata __at (0xE020) volatile uint8_t g_interp_test_outputs[20];
__xdata __at (0xE034) volatile uint8_t g_interp_test_done;
#else
#error "Этот стендовый main предназначен для SDCC MCS-51"
#endif

int main(void)
{
    uint8_t vector_index;

    for (vector_index = 0u; vector_index < 10u; ++vector_index) {
        uint8_t x_q4 = g_interp_test_inputs[(uint8_t)(vector_index * 2u)];
        uint8_t y_q4 = g_interp_test_inputs[(uint8_t)(vector_index * 2u + 1u)];
        uint16_t value;

        if ((x_q4 & 0x0Fu) == 0u && (y_q4 & 0x0Fu) == 0u) {
            value = Test_Interpolate((uint8_t)(x_q4 >> 4),
                (uint8_t)(y_q4 >> 4));
        } else {
            value = Test_Interpolate_Q4(x_q4, y_q4);
        }

        g_interp_test_outputs[(uint8_t)(vector_index * 2u)] =
            (uint8_t)value;
        g_interp_test_outputs[(uint8_t)(vector_index * 2u + 1u)] =
            (uint8_t)(value >> 8);
    }

    g_interp_test_done = 0xA5u;
    while (1) {
    }
}
