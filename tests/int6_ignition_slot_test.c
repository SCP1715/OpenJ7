#include "openj7/int6_ignition_slot.h"

#include <stdio.h>

int main(void)
{
    const uint8_t lookup_values[4] = {0x30U, 0x11U, 0x3BU, 0x22U};
    openj7_int6_ignition_slot_input input = {0};
    openj7_int6_ignition_slot_result result;
    uint8_t index;

    input.event_index = 3U;
    input.previous_event_index = 3U;
    input.rotation_counter = 2U;
    input.ram_90 = 0x55U;
    input.flags_2A = 0xA1U;
    if (openj7_int6_ignition_slot_step(&input, &result) == 0U
        || result.ram_90_written == 0U || result.ram_90 != 2U
        || result.lookup_performed != 0U) {
        fputs("INT6 event-index latch branch mismatch\n", stderr);
        return 1;
    }

    for (index = 0U; index < 4U; ++index) {
        input.lookup_values[index] = lookup_values[index];
    }
    input.lookup_values_valid = 1U;
    input.event_index = 8U;
    input.previous_event_index = 3U;
    input.rotation_counter = 1U;
    input.ram_90 = 0x77U;
    input.ram_7D = 0x05U;
    input.flags_27 = 0x20U;
    input.flags_2A = 0xA1U;
    input.flags_28 = 0x20U;
    input.timer_control = 0x40U;
    input.launch_offset = 0x20U;
    if (openj7_int6_ignition_slot_step(&input, &result) == 0U
        || result.ram_42 != 0x13U || result.ram_43 != 1U
        || result.ram_90 != 0x77U || result.ram_90_written != 0U
        || result.flags_2A != 0xA5U || result.flags_28 != 0x24U
        || result.timer_control != 0x42U || result.lookup_address != 0x8CU
        || result.destination_base != 0x10U
        || result.ignition_values[0] != 0x30U
        || result.ignition_values[1] != 0x11U
        || result.ignition_values[2] != 0x3BU
        || result.ignition_values[3] != 0x22U
        || result.lookup_performed == 0U) {
        fputs("INT6 odd ignition-slot branch mismatch\n", stderr);
        return 1;
    }

    input.event_index = 8U;
    input.previous_event_index = 8U;
    input.rotation_counter = 0U;
    input.ram_90 = 0x55U;
    input.ram_7D = 0x20U;
    input.flags_27 = 0x40U;
    input.flags_2A = 0U;
    input.flags_28 = 0U;
    input.timer_control = 0U;
    input.launch_offset = 0x20U;
    if (openj7_int6_ignition_slot_step(&input, &result) == 0U
        || result.ram_90_written == 0U || result.ram_90 != 0U
        || result.ram_42 != 0xF8U || result.lookup_address != 0x88U
        || result.destination_base != 0x14U
        || result.ignition_values[0] != 0x14U
        || result.ignition_values[1] != 0x11U
        || result.ignition_values[2] != 0x1FU
        || result.ignition_values[3] != 0x22U) {
        fputs("INT6 even ignition-slot/wrap branch mismatch\n", stderr);
        return 1;
    }

    input.lookup_values_valid = 0U;
    if (openj7_int6_ignition_slot_step(&input, &result) != 0U) {
        fputs("null ignition lookup source was accepted\n", stderr);
        return 1;
    }

    puts("INT6 ignition-slot tests passed");
    return 0;
}
