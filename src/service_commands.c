#include "openj7/service_commands.h"

static int signal_index(uint8_t command)
{
    switch (command) {
    case 'I': return 0;
    case 'J': return 1;
    case 'K': return 2;
    case 'L': return 3;
    case 'M': return 4;
    case 'N': return 5;
    default: return -1;
    }
}

static uint8_t signal_flag(uint8_t command)
{
    switch (command) {
    case 'I': return 0x01U;
    case 'J': return 0x04U;
    case 'K': return 0x08U;
    case 'L': return 0x02U;
    case 'M': return 0x10U;
    case 'N': return 0x80U;
    default: return 0U;
    }
}

static uint8_t port_status_bit(const openj7_service_state *state,
    uint8_t command)
{
    static const uint8_t bit_positions[6] = { 2U, 1U, 0U, 3U, 4U, 6U };

    return (uint8_t)((state->port_state_bits
        >> bit_positions[command - 1U]) & 1U);
}

static openj7_service_result output_control_apply(
    openj7_service_state *state, uint8_t command, uint8_t operation,
    uint8_t input_value, uint8_t *result_value)
{
    uint8_t value = 0U;

    if (command <= 4U) {
        static const uint8_t control_masks[4] = {
            0x01U, 0x02U, 0x04U, 0x08U
        };
        static const uint8_t f6_masks[4] = {
            0xFBU, 0xFDU, 0xFEU, 0xF7U
        };
        uint8_t index = (uint8_t)(command - 1U);

        if (operation == 0U || operation == 1U) {
            if (operation == 0U) {
                state->control_flags &= 0xF7U;
                state->state_byte_a &= 0xF0U;
            }
            value = port_status_bit(state, command);
        } else if (operation == 6U) {
            if ((state->state_byte_a & 0x0FU) != 0U
                || (state->state_byte_b & 0xF0U) != 0U) {
                state->event_parameter_secondary = 0U;
                state->event_control_flags = 1U;
                value = 0U;
            } else {
                if (state->control_bit_d == 0U) {
                    state->control_flags |= 0x08U;
                    state->runtime_flag_group &= 0xF7U;
                }
                state->state_byte_a |= control_masks[index];
                state->state_byte_c &= f6_masks[index];
                if (input_value == 0U) {
                    state->port_state_bits |= (uint8_t)(1U
                        << (command == 1U ? 2U : command == 2U ? 1U
                            : command == 3U ? 0U : 3U));
                    state->runtime_state_flags |= control_masks[index];
                    state->event_parameter_secondary = 0U;
                    state->event_control_flags = 1U;
                } else if (state->control_bit_d != 0U) {
                    state->control_flags &= 0xF7U;
                    state->state_byte_a &= 0xF0U;
                    if (result_value != 0) {
                        *result_value = 0x35U;
                    }
                    return OPENJ7_SERVICE_STATUS_ERROR;
                } else {
                    state->runtime_state_flags &=
                        (uint8_t)~control_masks[index];
                    state->event_parameter_primary = 0x05U;
                    state->event_parameter_secondary = 0x09U;
                    state->event_control_flags = 0x63U;
                    value = 1U;
                }
            }
        } else {
            if (result_value != 0) {
                *result_value = 0x25U;
            }
            return OPENJ7_SERVICE_STATUS_ERROR;
        }
    } else {
        uint8_t control_mask = command == 5U ? 0x10U : 0x20U;
        uint8_t set_mask = command == 5U ? 0x90U : 0x60U;

        if (operation == 0U || operation == 1U) {
            if (operation == 0U) {
                state->state_byte_a &= (uint8_t)~control_mask;
            }
            value = port_status_bit(state, command);
        } else if (operation == 6U) {
            state->state_byte_a = (uint8_t)((state->state_byte_a & 0xDFU)
                | control_mask);
            state->port_state_bits |= set_mask;
            if (input_value == 0U) {
                state->state_byte_a &= (uint8_t)~control_mask;
            } else {
                state->event_argument_first = 0x09U;
                state->event_argument_second = 0x08U;
                state->event_argument_flags = 0x14U;
                value = 1U;
            }
        } else {
            if (result_value != 0) {
                *result_value = 0x25U;
            }
            return OPENJ7_SERVICE_STATUS_ERROR;
        }
    }

    if (result_value != 0) {
        *result_value = value;
    }
    return OPENJ7_SERVICE_OK;
}

void openj7_service_state_init(openj7_service_state *state,
    const uint8_t initial_values[6])
{
    uint8_t i;

    if (state == 0) {
        return;
    }
    state->pending_flags = 0U;
    state->ignition_raw_advance = 0U;
    state->ignition_override_active = 0U;
    state->auxiliary_mode_selector = 0U;
    state->special_mode_pending = 0U;
    state->auxiliary_pending_flags = 0U;
    state->value_64 = 0U;
    state->auxiliary_control_value = 0U;
    state->control_bit_a = 0U;
    state->control_bit_b = 0U;
    state->pending_status_bit = 0U;
    state->status_latch_bits = 0U;
    state->control_flags = 0U;
    state->signal_status_flags = 0U;
    state->runtime_flag_group = 0U;
    state->control_bit_c = 0U;
    state->state_byte_a = 0U;
    state->state_byte_b = 0U;
    state->state_byte_c = 0U;
    state->port_state_bits = 0U;
    state->runtime_state_flags = 0U;
    state->control_bit_d = 0U;
    state->event_parameter_primary = 0U;
    state->event_parameter_secondary = 0U;
    state->event_control_flags = 0U;
    state->event_argument_first = 0U;
    state->event_argument_second = 0U;
    state->event_argument_flags = 0U;
    for (i = 0U; i < 6U; ++i) {
        state->values[i] = initial_values != 0 ? initial_values[i] : 0U;
    }
}

openj7_service_result openj7_service_apply_command(
    openj7_service_state *state, uint8_t command, uint8_t operation,
    uint8_t input_value, uint8_t *result_value)
{
    int index;
    uint8_t flag;

    if (state == 0) {
        return OPENJ7_SERVICE_UNKNOWN_COMMAND;
    }
    if (command >= 1U && command <= 6U) {
        return output_control_apply(state, command, operation, input_value,
            result_value);
    }
    if (command == 'q') {
        state->auxiliary_mode_selector = operation;
        return OPENJ7_SERVICE_STATE_ONLY;
    }
    if (command == 'r') {
        if (operation == 1U) {
            state->special_mode_pending = 1U;
        }
        return OPENJ7_SERVICE_STATE_ONLY;
    }
    if (command == 0x41U || command == 0x42U) {
        uint8_t pending_flag = command == 0x41U ? 0x20U : 0x40U;

        if (operation == 0U) {
            state->auxiliary_pending_flags = (uint8_t)(
                state->auxiliary_pending_flags & (uint8_t)~pending_flag);
        } else if (operation == 7U) {
            state->auxiliary_pending_flags = (uint8_t)(
                state->auxiliary_pending_flags | pending_flag);
            if (command == 0x41U) {
                state->value_64 = input_value;
            } else {
                state->auxiliary_control_value = input_value;
            }
        } else if (operation != 1U) {
            return OPENJ7_SERVICE_BAD_OPERATION;
        }
        return OPENJ7_SERVICE_STATE_ONLY;
    }
    if (command == 0x4AU) {
        if (operation == 0U) {
            state->ignition_override_active = 0U;
        } else if (operation == 7U) {
            state->ignition_raw_advance = input_value;
            state->ignition_override_active = 1U;
        } else if (operation != 1U) {
            return OPENJ7_SERVICE_BAD_OPERATION;
        }
        if (result_value != 0) {
            *result_value = state->ignition_raw_advance;
        }
        return OPENJ7_SERVICE_OK;
    }
    if (command == 0x0FU) {
        if (operation == 0U) {
            state->control_bit_a = 1U;
            if (result_value != 0) {
                *result_value = 0U;
            }
        } else if (operation == 1U) {
            state->control_bit_b = (uint8_t)(state->control_bit_a == 0U);
            if (result_value != 0) {
                *result_value = state->control_bit_b;
            }
        } else if (operation == 6U) {
            state->control_bit_b = (uint8_t)(input_value != 0U);
            state->control_bit_a = (uint8_t)(state->control_bit_b == 0U);
            if (result_value != 0) {
                *result_value = state->control_bit_b;
            }
        } else {
            return OPENJ7_SERVICE_BAD_OPERATION;
        }
        return OPENJ7_SERVICE_OK;
    }
    if (command == 0x0DU) {
        if (operation == 0U || operation == 1U) {
            if (operation == 0U) {
                state->pending_status_bit = 0U;
            }
            if (result_value != 0) {
                *result_value = (uint8_t)(state->status_latch_bits != 0U);
            }
        } else if (operation == 6U) {
            state->pending_status_bit = 1U;
            state->status_latch_bits = input_value != 0U ? 0x40U : 0U;
            if (result_value != 0) {
                *result_value = (uint8_t)(state->status_latch_bits != 0U);
            }
        } else {
            return OPENJ7_SERVICE_BAD_OPERATION;
        }
        return OPENJ7_SERVICE_OK;
    }
    if (command >= 0x09U && command <= 0x0CU) {
        uint8_t flag_mask;
        uint8_t status_bit;
        uint8_t output_mask;

        switch (command) {
        case 0x09U:
            flag_mask = 0x08U;
            status_bit = 3U;
            output_mask = 0x08U;
            break;
        case 0x0AU:
            flag_mask = 0x01U;
            status_bit = 4U;
            output_mask = 0x01U;
            break;
        case 0x0BU:
            flag_mask = 0x04U;
            status_bit = 5U;
            output_mask = 0x04U;
            break;
        default:
            flag_mask = 0x02U;
            status_bit = 0U;
            output_mask = 0x02U;
            break;
        }
        if (operation == 0U || operation == 1U) {
            if (operation == 0U) {
                state->control_flags = (uint8_t)(state->control_flags
                    & (uint8_t)~flag_mask);
            }
            if (result_value != 0) {
                *result_value = command == 0x0CU ? state->control_bit_c
                    : (uint8_t)((state->signal_status_flags >> status_bit) & 1U);
            }
        } else if (operation == 6U) {
            state->control_flags = (uint8_t)(state->control_flags | flag_mask);
            if (input_value != 0U) {
                state->runtime_flag_group = (uint8_t)(state->runtime_flag_group
                    | output_mask);
            } else {
                state->runtime_flag_group = (uint8_t)(state->runtime_flag_group
                    & (uint8_t)~output_mask);
            }
            if (result_value != 0) {
                *result_value = (uint8_t)(input_value != 0U);
            }
        } else {
            return OPENJ7_SERVICE_BAD_OPERATION;
        }
        return OPENJ7_SERVICE_OK;
    }
    index = signal_index(command);
    if (index < 0) {
        return OPENJ7_SERVICE_UNKNOWN_COMMAND;
    }
    flag = signal_flag(command);

    if (operation == 0U) {
        state->pending_flags = (uint8_t)(state->pending_flags
            & (uint8_t)~flag);
    } else if (operation == 7U) {
        state->values[index] = input_value;
        state->pending_flags = (uint8_t)(state->pending_flags | flag);
    } else if (operation != 1U) {
        return OPENJ7_SERVICE_BAD_OPERATION;
    }

    if (result_value != 0) {
        *result_value = state->values[index];
    }
    return OPENJ7_SERVICE_OK;
}

openj7_service_dispatch_status openj7_service_dispatch_frame(
    const openj7_diag_frame_parser *frame,
    openj7_service_state *state,
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE],
    uint8_t *response_size)
{
    uint16_t checksum_index;
    uint16_t i;
    uint8_t checksum = 0U;
    uint8_t command_index;
    uint8_t subcommand_index;
    uint8_t operation_index;
    uint8_t operation;
    uint8_t input_value = 0U;
    uint8_t result_value = 0U;
    uint8_t subcommand;
    openj7_service_result apply_result;

    if (response_size != 0) {
        *response_size = 0U;
    }
    if (frame == 0 || state == 0 || response == 0 || frame->expected < 4U
        || frame->received != frame->expected
        || (frame->bytes[0] & 0xC0U) != 0x80U
        || frame->bytes[1] != 0x10U) {
        return OPENJ7_SERVICE_FRAME_BAD;
    }

    checksum_index = (uint16_t)frame->expected - 1U;
    for (i = 0U; i < checksum_index; ++i) {
        checksum = (uint8_t)(checksum + frame->bytes[i]);
    }
    if (checksum != frame->bytes[checksum_index]) {
        return OPENJ7_SERVICE_FRAME_BAD;
    }

    command_index = 4U;
    if ((uint16_t)command_index >= checksum_index) {
        return OPENJ7_SERVICE_FRAME_BAD;
    }
    if (frame->bytes[command_index] != 0x30U) {
        return OPENJ7_SERVICE_FRAME_IGNORED;
    }
    subcommand_index = (uint8_t)(command_index + 1U);
    operation_index = (uint8_t)(command_index + 2U);
    if ((uint16_t)operation_index >= checksum_index) {
        return OPENJ7_SERVICE_FRAME_BAD;
    }

    subcommand = frame->bytes[subcommand_index];
    operation = frame->bytes[operation_index];
    if (((operation == 7U && ((subcommand >= 'I' && subcommand <= 'N')
        || subcommand == 0x41U || subcommand == 0x42U
        || subcommand == 0x4AU))
        || (operation == 6U
            && ((subcommand >= 0x01U && subcommand <= 0x06U)
                || (subcommand >= 0x09U && subcommand <= 0x0CU)
                || subcommand == 0x0DU
                || subcommand == 0x0FU)))) {
        if ((uint16_t)operation_index + 1U >= checksum_index) {
            return OPENJ7_SERVICE_FRAME_BAD;
        }
        input_value = frame->bytes[operation_index + 1U];
    }

    apply_result = openj7_service_apply_command(state, subcommand, operation,
        input_value, &result_value);
    if (apply_result == OPENJ7_SERVICE_STATUS_ERROR) {
        openj7_build_status_response(frame->bytes[2], 0x30U,
            result_value, response);
        if (response_size != 0) {
            *response_size = OPENJ7_STATUS_RESPONSE_SIZE;
        }
        return OPENJ7_SERVICE_STATUS_READY;
    }
    if (apply_result == OPENJ7_SERVICE_UNKNOWN_COMMAND
        || apply_result == OPENJ7_SERVICE_BAD_OPERATION) {
        openj7_build_status_response(frame->bytes[2], 0x30U,
            0x25U, response);
        if (response_size != 0) {
            *response_size = OPENJ7_STATUS_RESPONSE_SIZE;
        }
        return OPENJ7_SERVICE_STATUS_READY;
    }
    if (apply_result == OPENJ7_SERVICE_UNKNOWN_COMMAND) {
        return OPENJ7_SERVICE_COMMAND_UNKNOWN;
    }
    if (apply_result == OPENJ7_SERVICE_BAD_OPERATION) {
        return OPENJ7_SERVICE_OPERATION_INVALID;
    }
    if (apply_result == OPENJ7_SERVICE_STATE_ONLY) {
        return OPENJ7_SERVICE_STATE_UPDATED;
    }

    openj7_build_extended_response(frame->bytes[2], subcommand,
        operation, result_value, response);
    if (response_size != 0) {
        *response_size = OPENJ7_EXTENDED_RESPONSE_SIZE;
    }
    return OPENJ7_SERVICE_RESPONSE_READY;
}
