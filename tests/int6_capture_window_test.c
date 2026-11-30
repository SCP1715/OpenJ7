#include "openj7/int6_capture_window.h"

#include <stdio.h>

static int expect(uint8_t low, uint8_t high, uint8_t flags,
    uint8_t index, uint8_t limit, uint8_t next_index)
{
    openj7_int6_capture_window_result result;

    if (openj7_int6_capture_window_step(low, high, flags, index, limit,
            &result) == 0U
        || result.previous_compare_low != low
        || result.previous_compare_high != high
        || result.flags_26 != (uint8_t)(flags | 0x04U)
        || result.window_index != next_index) {
        fprintf(stderr, "capture-window mismatch: index=%u limit=%u\n",
            (unsigned int)index, (unsigned int)limit);
        return 0;
    }
    return 1;
}

int main(void)
{
    if (openj7_int6_capture_window_step(0U, 0U, 0U, 0U, 0U, 0) != 0U
        || !expect(0x34U, 0x12U, 0xA1U, 0U, 4U, 1U)
        || !expect(0xFFU, 0xFFU, 0U, 0xFEU, 0xFFU, 1U)
        || !expect(0x01U, 0x02U, 0x20U, 0xFFU, 0U, 0U)
        || !expect(0x03U, 0x04U, 0x10U, 7U, 3U, 1U)
        || !expect(0x05U, 0x06U, 0x00U, 7U, 2U, 0U)) {
        fputs("INT6 capture-window tests failed\n", stderr);
        return 1;
    }

    puts("INT6 capture-window tests passed");
    return 0;
}
