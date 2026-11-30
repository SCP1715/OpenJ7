#include "openj7/byte_step.h"

#include <assert.h>

int main(void)
{
    for (unsigned int previous = 0U; previous <= 0xFFU; ++previous) {
        for (unsigned int control = 0U; control <= 1U; ++control) {
            uint8_t expected_value;
            uint8_t expected_carry;
            openj7_byte_step_result_t observed = openj7_byte_step(
                (uint8_t)previous, (uint8_t)control);

            if ((previous & 0x3FU) != 0U) {
                expected_value = (uint8_t)(previous - 1U);
                expected_carry = (uint8_t)control;
            }
            else if (control != 0U) {
                expected_value = 0x20U;
                expected_carry = 0U;
            }
            else {
                expected_value = 0x68U;
                expected_carry = 1U;
            }
            assert(observed.next_value == expected_value);
            assert(observed.carry_out == expected_carry);
        }
    }
    return 0;
}
