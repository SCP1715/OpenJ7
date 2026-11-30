#include "openj7/int6_cc1_capture.h"

#include <stdio.h>

static int expect(uint8_t pointer, uint8_t next, uint16_t address)
{
    openj7_int6_cc1_capture_result result;

    if (openj7_int6_cc1_capture_plan(0U, 0x04U, 0x1000U, 0x0FFFU,
            pointer, &result) == 0U
        || result.compare_delta != 1U || result.data_low != 1U
        || result.data_high != 0U || result.ring_pointer != next
        || result.internal_ring_address != next
        || result.internal_pointer_address != 0xBEU
        || result.ring_address != address
        || result.ring_pointer_address != 0xF9EBU
        || result.flags_28_set_mask != 0x40U) {
        fprintf(stderr, "CC1 capture ring mismatch: ptr=%02X\n",
            (unsigned int)pointer);
        return 0;
    }
    return 1;
}

int main(void)
{
    openj7_int6_cc1_capture_result result;

    if (openj7_int6_cc1_capture_plan(0U, 0x04U, 0U, 0xFFFFU,
            0xB0U, &result) == 0U || result.compare_delta != 1U
        || result.ring_pointer != 0xB2U
        || result.internal_ring_address != 0xB2U
        || result.internal_pointer_address != 0xBEU
        || result.ring_address != 0xF9DFU
        || !expect(0xBCU, 0xB0U, 0xF9DDU)
        || openj7_int6_cc1_capture_plan(1U, 0x04U, 1U, 0U,
            0xB0U, &result) != 0U
        || openj7_int6_cc1_capture_plan(0U, 0U, 1U, 0U,
            0xB0U, &result) != 0U
        || openj7_int6_cc1_capture_plan(0U, 0x04U, 1U, 0U,
            0xAFU, &result) != 0U
        || openj7_int6_cc1_capture_plan(0U, 0x04U, 1U, 0U,
            0xBBU, &result) != 0U
        || openj7_int6_cc1_capture_plan(0U, 0x04U, 1U, 0U,
            0xBDU, &result) != 0U
        || openj7_int6_cc1_capture_plan(0U, 0x04U, 1U, 0U,
            0xFFU, &result) != 0U) {
        fputs("INT6 CC1 capture tests failed\n", stderr);
        return 1;
    }

    puts("INT6 CC1 capture tests passed");
    return 0;
}
