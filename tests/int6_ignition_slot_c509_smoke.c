#include "openj7/int6_ignition_slot_c509.h"

#if !defined(__SDCC_mcs51)
#error "This adapter smoke test requires SDCC MCS-51"
#endif

__sfr __at (0x88) TEST_TCON;
__sfr __at (0x81) TEST_SP;
__xdata __at (0xF9F0) volatile uint8_t test_result[6];
__xdata __at (0xF980) openj7_int6_event_runtime_input scheduler_input;
__xdata __at (0xF9C0) openj7_ccu_event_plan scheduler_plan;
__idata __at (0x10) volatile uint8_t test_ignition_output[8];
__idata __at (0x27) volatile uint8_t test_flags_27;
__idata __at (0x28) volatile uint8_t OPENJ7_INT6_FLAGS_BYTE;
__idata __at (0x2A) volatile uint8_t test_flags_2A;
__idata __at (0x40) volatile uint8_t test_rotation_counter;
__idata __at (0x42) volatile uint8_t test_previous_event;
__idata __at (0x59) volatile uint8_t test_launch_offset;
__idata __at (0x7D) volatile uint8_t test_ram_7D;
__idata __at (0x80) volatile uint8_t test_lookup_table[16];
__idata __at (0xF0) volatile uint8_t test_stack_guard[16];

typedef volatile __idata uint8_t *test_idata_ptr;

void main(void)
{
    uint8_t index;
    uint8_t stack_guard_ok = 1U;

    for (index = 0U; index < 16U; ++index) {
        test_stack_guard[index] = 0xA5U;
    }
    test_flags_27 = 0x60U;
    OPENJ7_INT6_FLAGS_BYTE = 0x20U;
    test_flags_2A = 0xA1U;
    test_rotation_counter = 1U;
    test_previous_event = 3U;
    test_ram_7D = 5U;
    test_launch_offset = 0x20U;
    TEST_TCON = 0x40U;
    test_lookup_table[0x0CU] = 0x30U;
    test_lookup_table[0x0DU] = 0x11U;
    test_lookup_table[0x0EU] = 0x3BU;
    test_lookup_table[0x0FU] = 0x22U;

    test_result[0] = (uint8_t)(
        openj7_int6_ignition_slot_apply_c509(8U) != 0U
        && test_previous_event == 0x13U
        && test_flags_2A == 0xA5U
        && OPENJ7_INT6_FLAGS_BYTE == 0x24U
        && TEST_TCON == 0x42U
        && test_ignition_output[0] == 0x14U
        && test_ignition_output[1] == 0x11U
        && test_ignition_output[2] == 0x1FU
        && test_ignition_output[3] == 0x22U);

    test_previous_event = 4U;
    test_rotation_counter = 2U;
    ((test_idata_ptr)0U)[0x90U] = 0xA5U;
    test_result[1] = (uint8_t)(
        openj7_int6_ignition_slot_apply_c509(4U) != 0U
        && ((test_idata_ptr)0U)[0x90U] == 2U);
    for (index = 0U; index < 16U; ++index) {
        if (test_stack_guard[index] != 0xA5U) {
            stack_guard_ok = 0U;
        }
    }
    test_result[2] = (uint8_t)(stack_guard_ok != 0U
        && TEST_SP >= 0x90U && TEST_SP <= 0xEFU);

    ((test_idata_ptr)0U)[0x10U] = 1U;
    ((test_idata_ptr)0U)[0x11U] = 0x20U;
    ((test_idata_ptr)0U)[0x12U] = 2U;
    ((test_idata_ptr)0U)[0x13U] = 0x40U;
    ((test_idata_ptr)0U)[0x14U] = 3U;
    ((test_idata_ptr)0U)[0x15U] = 0x60U;
    ((test_idata_ptr)0U)[0x16U] = 4U;
    ((test_idata_ptr)0U)[0x17U] = 0x80U;
    test_result[3] = (uint8_t)(
        openj7_int6_ignition_slot_read_scheduler_inputs_c509(
            &scheduler_input) != 0U
        && scheduler_input.event_indices[0] == 1U
        && scheduler_input.event_fractions[0] == 0x20U
        && scheduler_input.event_indices[1] == 2U
        && scheduler_input.event_fractions[1] == 0x40U
        && scheduler_input.event_indices[2] == 3U
        && scheduler_input.event_fractions[2] == 0x60U
        && scheduler_input.event_indices[3] == 4U
        && scheduler_input.event_fractions[3] == 0x80U);

    test_rotation_counter = 1U;
    test_previous_event = 3U;
    test_flags_27 = 0x60U;
    OPENJ7_INT6_FLAGS_BYTE = 0x20U;
    test_flags_2A = 0xA1U;
    TEST_TCON = 0x40U;
    test_result[4] = (uint8_t)(
        openj7_int6_ignition_slot_apply_c509(8U) != 0U
        && openj7_int6_ignition_slot_read_scheduler_inputs_c509(
            &scheduler_input) != 0U
        && scheduler_input.event_indices[0] == 0x14U
        && scheduler_input.event_fractions[0] == 0x11U
        && scheduler_input.event_indices[1] == 0x1FU
        && scheduler_input.event_fractions[1] == 0x22U);
    scheduler_input.output_mode = 3U;
    scheduler_input.option_0d_5 = 0U;
    scheduler_input.flag_2a_2 = 0U;
    scheduler_input.flag_68 = 1U;
    scheduler_input.base_count = 0x1000U;
    scheduler_input.event_interval = 0x0200U;
    test_result[5] = (uint8_t)(
        openj7_ccu_event_plan_build(0x14U, scheduler_input.event_indices,
            scheduler_input.output_mode, scheduler_input.option_0d_5,
            scheduler_input.flag_2a_2, scheduler_input.flag_68,
            scheduler_input.base_count, scheduler_input.event_interval,
            scheduler_input.event_fractions, &scheduler_plan) != 0U
        && scheduler_plan.action_count == 1U
        && scheduler_plan.actions[0].write_count == 1U
        && scheduler_plan.actions[0].writes[0].channel == 4U
        && scheduler_plan.actions[0].writes[0].compare_value == 0x1044U
        && scheduler_plan.actions[0].port4_clear_mask == 0x10U);

}
