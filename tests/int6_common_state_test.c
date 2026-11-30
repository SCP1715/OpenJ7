#include "openj7/int6_common_state.h"

#include <stdio.h>

int main(void)
{
    openj7_int6_common_state input = {
        0U, 3U, 0x08U, 0xA0U, 0x40U,
        0x11U, 0x22U, 0x33U, 0U, 0U, 0U,
        3U, 1U, 5U, 7U, 2U, 0U, 0x44U, 0U
    };
    openj7_int6_common_state result;

    if (openj7_int6_common_state_step(0, &result) != 0U
        || openj7_int6_common_state_step(&input, 0) != 0U) {
        fputs("null INT6 common-state argument was accepted\n", stderr);
        return 1;
    }

    if (openj7_int6_common_state_step(&input, &result) == 0U
        || result.flags_26 != 0x38U || result.flags_28 != 0xA1U
        || result.timer_control != 0x42U || result.ram_34 != 0x11U
        || result.ram_35 != 0x22U || result.ram_33 != 0x33U
        || result.ram_7F != 0x44U || result.ram_30 != 0U
        || result.ram_31 != 0U || result.ram_32 != 0U
        || result.ram_56 != 0U || result.ram_41 != 1U
        || result.ram_3C != 5U || result.ram_3D != 7U) {
        fputs("matched-index INT6 common-state update mismatch\n", stderr);
        return 1;
    }

    if (openj7_int6_common_state_step(&input, &input) == 0U
        || input.flags_26 != result.flags_26
        || input.ram_34 != result.ram_34 || input.ram_41 != result.ram_41) {
        fputs("aliased INT6 common-state transform mismatch\n", stderr);
        return 1;
    }

    input.r5 = 0xF8U;
    input.flags_26 = 0x3CU;
    input.r7 = 4U;
    if (openj7_int6_common_state_step(&input, &result) == 0U
        || result.flags_26 != 0x20U || result.ram_34 != input.ram_34
        || result.ram_30 != input.ram_30 || result.ram_41 != input.ram_41
        || result.ram_3C != input.ram_3C
        || result.timer_control != input.timer_control) {
        fputs("flag-gated INT6 common-state branch mismatch\n", stderr);
        return 1;
    }

    puts("INT6 common-state tests passed");
    return 0;
}
