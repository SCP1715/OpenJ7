#include "openj7/byte_step.h"

openj7_byte_step_result_t openj7_byte_step(
    uint8_t previous_value, uint8_t control_bit)
{
    openj7_byte_step_result_t outcome;

    if ((previous_value & 0x3FU) != 0U) {
        outcome.next_value = (uint8_t)(previous_value - 1U);
        outcome.carry_out = control_bit != 0U ? 1U : 0U;
    }
    else if (control_bit != 0U) {
        outcome.next_value = 0x20U;
        outcome.carry_out = 0U;
    }
    else {
        outcome.next_value = 0x68U;
        outcome.carry_out = 1U;
    }
    return outcome;
}
