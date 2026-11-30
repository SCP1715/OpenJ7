#include "openj7/int6_ignition_slot.h"

static uint8_t rotate_left_twice(uint8_t value)
{
    value = (uint8_t)((value << 1) | (value >> 7));
    value = (uint8_t)((value << 1) | (value >> 7));
    return value;
}

static uint8_t add_launch_offset(uint8_t value, uint8_t launch_offset)
{
    value = (uint8_t)(value + launch_offset);
    if (value >= 0x3CU) {
        value = (uint8_t)(value - 0x3CU);
    }
    return value;
}

static void initialize_result(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_ignition_slot_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_ignition_slot_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t index;

    result->ram_42 = input->previous_event_index;
    result->ram_43 = input->rotation_counter;
    result->ram_90 = input->ram_90;
    result->flags_2A = input->flags_2A;
    result->flags_28 = input->flags_28;
    result->timer_control = input->timer_control;
    result->lookup_address = 0U;
    result->destination_base = 0U;
    result->ram_90_written = 0U;
    result->lookup_performed = 0U;
    for (index = 0U; index < 4U; ++index) {
        result->ignition_values[index] = 0U;
    }
}

static void apply_slot_eight(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_ignition_slot_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_ignition_slot_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t pointer;
    uint8_t index;

    result->ram_43 = input->rotation_counter;
    result->flags_2A = (uint8_t)((input->flags_2A & 0xFBU)
        | ((input->flags_27 & 0x20U) >> 3));
    result->flags_28 |= 0x04U;
    result->timer_control |= 0x02U;
    result->ram_42 = (uint8_t)(0x18U - input->ram_7D);

    pointer = (uint8_t)(input->rotation_counter ^ 0x02U);
    pointer = (uint8_t)(rotate_left_twice(pointer) + 0x80U);
    result->lookup_address = pointer;
    result->destination_base = (input->rotation_counter & 0x01U) != 0U
        ? 0x10U : 0x14U;
    result->lookup_performed = 1U;

    for (index = 0U; index < 4U; ++index) {
        uint8_t value = input->lookup_values[index];
        if ((index & 0x01U) == 0U && (input->flags_27 & 0x40U) != 0U) {
            value = add_launch_offset(value, input->launch_offset);
        }
        result->ignition_values[index] = value;
    }
}

uint8_t openj7_int6_ignition_slot_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_ignition_slot_input) input,
    OPENJ7_XDATA_POINTER(openj7_int6_ignition_slot_result) result)
    OPENJ7_INT6_BANKED_DEF
{
    if (input == 0 || result == 0
        || (input->event_index == 8U
            && input->lookup_values_valid == 0U)) {
        return 0U;
    }

    initialize_result(input, result);

    if (input->event_index == input->previous_event_index) {
        result->ram_90 = input->rotation_counter;
        result->ram_90_written = 1U;
    }

    if (input->event_index != 8U) {
        return 1U;
    }

    apply_slot_eight(input, result);
    return 1U;
}
