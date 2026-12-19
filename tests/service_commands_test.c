#include "openj7/service_commands.h"

#include <assert.h>

static void reads_acknowledges_and_writes_each_signal(void)
{
    static const uint8_t initial_values[6] = {
        0x10U, 0x20U, 0x30U, 0x40U, 0x50U, 0x60U
    };
    static const uint8_t slots[] = { 0U, 2U, 3U, 4U, 5U };
    static const uint8_t flags[6] = {
        0x01U, 0x04U, 0x08U, 0x02U, 0x10U, 0x80U
    };
    openj7_service_state state;
    uint8_t result = 0U;
    uint8_t slot;

    openj7_service_state_init(&state, initial_values);
    for (slot = 0U; slot < sizeof(slots); ++slot) {
        uint8_t i = slots[slot];
        uint8_t command = (uint8_t)('I' + i);
        assert(openj7_service_apply_command(&state, command, 1U,
            0xA5U, &result) == OPENJ7_SERVICE_OK);
        assert(result == initial_values[i]);
        assert(state.pending_flags == 0U);

        assert(openj7_service_apply_command(&state, command, 7U,
            (uint8_t)(0x70U + i), &result) == OPENJ7_SERVICE_OK);
        assert(result == (uint8_t)(0x70U + i));
        assert(state.values[i] == result);
        assert(state.pending_flags == flags[i]);

        assert(openj7_service_apply_command(&state, command, 0U,
            0U, &result) == OPENJ7_SERVICE_OK);
        assert(result == (uint8_t)(0x70U + i));
        assert(state.pending_flags == 0U);
    }
}

static void ignition_override_is_independent_of_signal_slots(void)
{
    const uint8_t initial[6] = { 0U, 0x20U, 0U, 0U, 0U, 0U };
    openj7_service_state state;
    uint8_t result = 0xFFU;

    openj7_service_state_init(&state, initial);
    assert(openj7_service_apply_command(&state, 'J', 1U, 0U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 0U && state.ignition_override_active == 0U);
    assert(openj7_service_apply_command(&state, 'J', 7U, 0x71U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 0x71U && state.ignition_override_active == 1U);
    assert(openj7_service_apply_command(&state, 'J', 2U, 0xA5U, &result)
        == OPENJ7_SERVICE_BAD_OPERATION);
    assert(openj7_service_apply_command(&state, 'J', 1U, 0U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 0x71U && state.ignition_override_active == 1U);
    assert(openj7_service_apply_command(&state, 'J', 0U, 0U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 0x71U && state.ignition_override_active == 0U);
    assert(state.values[1] == initial[1] && state.pending_flags == 0U);
}

static void rejects_unknown_commands_and_operations_without_mutation(void)
{
    static const uint8_t initial_values[6] = { 1U, 2U, 3U, 4U, 5U, 6U };
    openj7_service_state state;
    uint8_t result = 0xA5U;

    openj7_service_state_init(&state, initial_values);
    assert(openj7_service_apply_command(&state, 'O', 7U, 9U, &result)
        == OPENJ7_SERVICE_UNKNOWN_COMMAND);
    assert(openj7_service_apply_command(&state, 'I', 2U, 9U, &result)
        == OPENJ7_SERVICE_BAD_OPERATION);
    assert(state.values[0] == initial_values[0]);
    assert(state.pending_flags == 0U);
    assert(result == 0xA5U);
}

static void models_state_only_commands(void)
{
    openj7_service_state state;
    uint8_t result = 0xA5U;

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 'q', 0x42U, 0U, &result)
        == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.auxiliary_mode_selector == 0x42U);
    assert(result == 0xA5U);

    assert(openj7_service_apply_command(&state, 'r', 1U, 0U, &result)
        == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.special_mode_pending == 1U);
    assert(openj7_service_apply_command(&state, 'r', 0U, 0U, &result)
        == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.special_mode_pending == 1U);
}

static void models_auxiliary_41_42_state_effects_without_partial_replies(void)
{
    openj7_service_state state;
    uint8_t result = 0xA5U;

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 0x41U, 7U, 0x35U,
        &result) == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.value_64 == 0x35U);
    assert(state.auxiliary_pending_flags == 0x20U);
    assert(result == 0xA5U);

    assert(openj7_service_apply_command(&state, 0x42U, 7U, 0x76U,
        &result) == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.auxiliary_control_value == 0x76U);
    assert(state.auxiliary_pending_flags == 0x60U);

    assert(openj7_service_apply_command(&state, 0x41U, 0U, 0U,
        &result) == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.auxiliary_pending_flags == 0x40U);
    assert(state.value_64 == 0x35U);
    assert(openj7_service_apply_command(&state, 0x42U, 1U, 0U,
        &result) == OPENJ7_SERVICE_STATE_ONLY);
    assert(state.auxiliary_pending_flags == 0x40U);

    assert(openj7_service_apply_command(&state, 0x42U, 2U, 0x99U,
        &result) == OPENJ7_SERVICE_BAD_OPERATION);
    assert(state.auxiliary_control_value == 0x76U);
    assert(state.auxiliary_pending_flags == 0x40U);
}

static void models_0f_bit_transitions_and_boolean_reply_value(void)
{
    openj7_service_state state;
    uint8_t result = 0xA5U;

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 0x0FU, 1U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(state.control_bit_b == 1U && result == 1U);

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 0x0FU, 0U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(state.control_bit_a == 1U && state.control_bit_b == 0U && result == 0U);

    assert(openj7_service_apply_command(&state, 0x0FU, 1U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(state.control_bit_b == 0U && result == 0U);

    assert(openj7_service_apply_command(&state, 0x0FU, 6U, 0x80U,
        &result) == OPENJ7_SERVICE_OK);
    assert(state.control_bit_b == 1U && state.control_bit_a == 0U && result == 1U);
    assert(openj7_service_apply_command(&state, 0x0FU, 6U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(state.control_bit_b == 0U && state.control_bit_a == 1U && result == 0U);

    assert(openj7_service_apply_command(&state, 0x0FU, 7U, 1U,
        &result) == OPENJ7_SERVICE_BAD_OPERATION);
}

static void models_status_latch_operations(void)
{
    openj7_service_state state;
    uint8_t result = 0xA5U;

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 0x0DU, 1U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 0U && state.pending_status_bit == 0U);

    assert(openj7_service_apply_command(&state, 0x0DU, 6U, 0x80U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.pending_status_bit == 1U
        && state.status_latch_bits == 0x40U);

    assert(openj7_service_apply_command(&state, 0x0DU, 0U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.pending_status_bit == 0U
        && state.status_latch_bits == 0x40U);

    assert(openj7_service_apply_command(&state, 0x0DU, 6U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 0U && state.pending_status_bit == 1U
        && state.status_latch_bits == 0U);
}

static void models_09_status_and_boolean_latch_operations(void)
{
    openj7_service_state state;
    uint8_t result = 0xA5U;

    openj7_service_state_init(&state, NULL);
    state.signal_status_flags = 0x08U;
    assert(openj7_service_apply_command(&state, 0x09U, 1U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.control_flags == 0U);

    assert(openj7_service_apply_command(&state, 0x09U, 0U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.control_flags == 0U);

    assert(openj7_service_apply_command(&state, 0x09U, 6U, 0x22U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.control_flags == 0x08U
        && state.runtime_flag_group == 0x08U);

    assert(openj7_service_apply_command(&state, 0x09U, 6U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 0U && state.control_flags == 0x08U
        && state.runtime_flag_group == 0U);

    assert(openj7_service_apply_command(&state, 0x09U, 2U, 1U,
        &result) == OPENJ7_SERVICE_BAD_OPERATION);

    state.signal_status_flags = 0x30U;
    assert(openj7_service_apply_command(&state, 0x0AU, 1U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U);
    assert(openj7_service_apply_command(&state, 0x0BU, 0U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && (state.control_flags & 0x04U) == 0U);
    assert(openj7_service_apply_command(&state, 0x0AU, 0U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && (state.control_flags & 0x01U) == 0U);
    assert(openj7_service_apply_command(&state, 0x0AU, 6U, 0x80U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && (state.control_flags & 0x01U) != 0U
        && (state.runtime_flag_group & 0x01U) != 0U);
    assert(openj7_service_apply_command(&state, 0x0BU, 6U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 0U && (state.control_flags & 0x04U) != 0U
        && (state.runtime_flag_group & 0x04U) == 0U);
    state.control_bit_c = 1U;
    assert(openj7_service_apply_command(&state, 0x0CU, 0U, 0U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && (state.control_flags & 0x02U) == 0U);
    assert(openj7_service_apply_command(&state, 0x0CU, 6U, 1U,
        &result) == OPENJ7_SERVICE_OK);
    assert(result == 1U && (state.control_flags & 0x02U) != 0U
        && (state.runtime_flag_group & 0x02U) != 0U);
}

static void feed_service_request(openj7_diag_frame_parser *parser,
    const uint8_t *bytes, uint8_t length)
{
    uint8_t i;

    openj7_diag_frame_parser_init(parser);
    for (i = 0U; i < length; ++i) {
        openj7_diag_frame_status status = openj7_diag_frame_feed(
            parser, bytes[i]);
        assert(status == (i + 1U == length
            ? OPENJ7_DIAG_FRAME_READY : OPENJ7_DIAG_FRAME_NEED_MORE));
    }
}

static uint8_t frame_checksum(const uint8_t *bytes, uint8_t length)
{
    uint8_t checksum = 0U;
    uint8_t i;

    for (i = 0U; i < length; ++i) {
        checksum = (uint8_t)(checksum + bytes[i]);
    }
    return checksum;
}

static void dispatches_valid_short_and_extended_service_requests(void)
{
    uint8_t write_frame[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 'I', 0x07U, 0xA6U, 0U
    };
    uint8_t read_frame[8] = {
        0x84U, 0x10U, 0x21U, 0x00U, 0x30U, 'I', 0x01U, 0U
    };
    uint8_t q_frame[8] = {
        0x84U, 0x10U, 0x21U, 0x00U, 0x30U, 'q', 0x55U, 0U
    };
    uint8_t auxiliary_write[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 0x41U, 0x07U, 0x5AU, 0U
    };
    uint8_t flag_request[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 0x0FU, 0x06U, 0x01U, 0U
    };
    uint8_t latch_request[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 0x0DU, 0x06U, 0U, 0U
    };
    uint8_t signal_request[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 0x09U, 0x06U, 0U, 0U
    };
    uint8_t signal_request_0a[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 0x0AU, 0x06U, 1U, 0U
    };
    openj7_diag_frame_parser parser;
    openj7_service_state state;
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE];
    uint8_t response_size = 0U;
    uint8_t initial[6] = { 0U, 0U, 0U, 0U, 0U, 0U };

    openj7_service_state_init(&state, initial);
    write_frame[8] = frame_checksum(write_frame, 8U);
    feed_service_request(&parser, write_frame, sizeof(write_frame));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_RESPONSE_READY);
    assert(response_size == OPENJ7_EXTENDED_RESPONSE_SIZE);
    assert(state.values[0] == 0xA6U);
    assert(state.pending_flags == 0x01U);
    assert(response[1] == 0x21U && response[4] == 'I'
        && response[5] == 0x07U && response[6] == 0xA6U);

    read_frame[7] = frame_checksum(read_frame, 7U);
    feed_service_request(&parser, read_frame, sizeof(read_frame));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_RESPONSE_READY);
    assert(response[6] == 0xA6U);
    assert(response_size == OPENJ7_EXTENDED_RESPONSE_SIZE);

    q_frame[7] = frame_checksum(q_frame, 7U);
    feed_service_request(&parser, q_frame, sizeof(q_frame));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_STATE_UPDATED);
    assert(response_size == 0U);
    assert(state.auxiliary_mode_selector == 0x55U);

    auxiliary_write[8] = frame_checksum(auxiliary_write, 8U);
    feed_service_request(&parser, auxiliary_write, sizeof(auxiliary_write));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_STATE_UPDATED);
    assert(response_size == 0U);
    assert(state.value_64 == 0x5AU);
    assert(state.auxiliary_pending_flags == 0x20U);

    flag_request[8] = frame_checksum(flag_request, 8U);
    feed_service_request(&parser, flag_request, sizeof(flag_request));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_RESPONSE_READY);
    assert(response_size == OPENJ7_EXTENDED_RESPONSE_SIZE);
    assert(response[4] == 0x0FU && response[5] == 0x06U
        && response[6] == 1U);
    assert(state.control_bit_a == 0U && state.control_bit_b == 1U);

    latch_request[8] = frame_checksum(latch_request, 8U);
    feed_service_request(&parser, latch_request, sizeof(latch_request));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_RESPONSE_READY);
    assert(response_size == OPENJ7_EXTENDED_RESPONSE_SIZE);
    assert(response[4] == 0x0DU && response[5] == 0x06U
        && response[6] == 0U);
    assert(state.pending_status_bit == 1U && state.status_latch_bits == 0U);

    signal_request[8] = frame_checksum(signal_request, 8U);
    feed_service_request(&parser, signal_request, sizeof(signal_request));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_RESPONSE_READY);
    assert(response_size == OPENJ7_EXTENDED_RESPONSE_SIZE);
    assert(response[4] == 0x09U && response[5] == 0x06U
        && response[6] == 0U);
    assert(state.control_flags == 0x08U && state.runtime_flag_group == 0U);

    signal_request_0a[8] = frame_checksum(signal_request_0a, 8U);
    feed_service_request(&parser, signal_request_0a,
        sizeof(signal_request_0a));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_RESPONSE_READY);
    assert(response[4] == 0x0AU && response[5] == 0x06U
        && response[6] == 1U);
    assert(state.control_flags == 0x09U && state.runtime_flag_group == 0x01U);
}

static void models_output_commands_01_to_04_without_hardware_io(void)
{
    static const uint8_t port_masks[4] = { 0x04U, 0x02U, 0x01U, 0x08U };
    static const uint8_t control_masks[4] = {
        0x01U, 0x02U, 0x04U, 0x08U
    };
    static const uint8_t f6_masks[4] = {
        0xFBU, 0xFDU, 0xFEU, 0xF7U
    };
    openj7_service_state state;
    uint8_t result = 0xA5U;
    uint8_t i;

    openj7_service_state_init(&state, NULL);
    state.control_flags = 0xFFU;
    state.state_byte_a = 0xAFU;
    state.port_state_bits = port_masks[0];
    assert(openj7_service_apply_command(&state, 1U, 0U, 0U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.control_flags == 0xF7U
        && state.state_byte_a == 0xA0U);

    for (i = 0U; i < 4U; ++i) {
        openj7_service_state_init(&state, NULL);
        state.state_byte_c = 0xFFU;
        assert(openj7_service_apply_command(&state, (uint8_t)(i + 1U),
            6U, 0U, &result) == OPENJ7_SERVICE_OK);
        assert(result == 0U);
        assert(state.port_state_bits == port_masks[i]);
        assert(state.runtime_state_flags == control_masks[i]);
        assert(state.state_byte_a == control_masks[i]);
        assert(state.state_byte_c == f6_masks[i]);
        assert(state.control_flags == 0x08U && state.runtime_flag_group == 0U);
        assert(state.event_parameter_secondary == 0U && state.event_control_flags == 1U);

        assert(openj7_service_apply_command(&state, (uint8_t)(i + 1U),
            1U, 0U, &result) == OPENJ7_SERVICE_OK);
        assert(result == 1U);

        state.state_byte_a &= 0xF0U;
        state.control_bit_d = 1U;
        assert(openj7_service_apply_command(&state, (uint8_t)(i + 1U),
            6U, 1U, &result)
            == OPENJ7_SERVICE_STATUS_ERROR);
        assert(result == 0x35U && state.control_flags == 0U
            && state.state_byte_a == 0U);
    }

    openj7_service_state_init(&state, NULL);
    state.state_byte_a = 0x01U;
    state.state_byte_b = 0x10U;
    assert(openj7_service_apply_command(&state, 1U, 6U, 1U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 0U && state.event_parameter_secondary == 0U
        && state.event_control_flags == 1U && state.port_state_bits == 0U);

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 4U, 6U, 1U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.runtime_state_flags == 0U
        && state.event_parameter_primary == 5U && state.event_parameter_secondary == 9U
        && state.event_control_flags == 0x63U);
}

static void models_output_commands_05_and_06_and_error_response(void)
{
    openj7_service_state state;
    uint8_t result = 0U;

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 5U, 6U, 0U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 0U && state.port_state_bits == 0x90U
        && state.state_byte_a == 0U);
    assert(openj7_service_apply_command(&state, 5U, 1U, 0U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 1U);

    openj7_service_state_init(&state, NULL);
    assert(openj7_service_apply_command(&state, 6U, 6U, 1U, &result)
        == OPENJ7_SERVICE_OK);
    assert(result == 1U && state.port_state_bits == 0x60U
        && state.state_byte_a == 0x20U);
    assert(state.event_argument_first == 9U && state.event_argument_second == 8U
        && state.event_argument_flags == 0x14U);
    assert(openj7_service_apply_command(&state, 6U, 2U, 0U, &result)
        == OPENJ7_SERVICE_STATUS_ERROR);
    assert(result == 0x25U);
}

static void dispatches_output_control_errors_as_status_frames(void)
{
    uint8_t output_request[9] = {
        0x85U, 0x10U, 0x21U, 0x00U, 0x30U, 0x02U, 0x06U, 1U, 0U
    };
    openj7_diag_frame_parser parser;
    openj7_service_state state;
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE];
    uint8_t response_size = 0U;

    openj7_service_state_init(&state, NULL);
    state.control_bit_d = 1U;
    output_request[8] = frame_checksum(output_request, 8U);
    feed_service_request(&parser, output_request, sizeof(output_request));
    assert(openj7_service_dispatch_frame(&parser, &state, response,
        &response_size) == OPENJ7_SERVICE_STATUS_READY);
    assert(response_size == OPENJ7_STATUS_RESPONSE_SIZE);
    assert(response[0] == 0x83U && response[3] == 0x7FU
        && response[4] == 0x30U && response[5] == 0x35U);
    assert(response[6] == frame_checksum(response, 6U));
}

static void rejects_incomplete_or_unrelated_service_frames(void)
{
    uint8_t no_payload_write[8] = {
        0x84U, 0x10U, 0x21U, 0x00U, 0x30U, 'I', 0x07U, 0U
    };
    uint8_t no_payload_boolean[8] = {
        0x84U, 0x10U, 0x21U, 0x00U, 0x30U, 0x0AU, 0x06U, 0U
    };
    uint8_t unrelated_frame[8] = {
        0x84U, 0x10U, 0x21U, 0x00U, 0x31U, 'I', 0x01U, 0U
    };
    uint8_t unknown_subcommand[8] = {
        0x84U, 0x10U, 0x21U, 0x00U, 0x30U, 0x07U, 0x01U, 0U
    };
    openj7_diag_frame_parser parser;
    openj7_service_state state;
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE];
    uint8_t response_size = 0xFFU;

    openj7_service_state_init(&state, NULL);
    no_payload_write[7] = frame_checksum(no_payload_write, 7U);
    feed_service_request(&parser, no_payload_write, sizeof(no_payload_write));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_FRAME_BAD);
    assert(response_size == 0U && state.values[0] == 0U);

    no_payload_boolean[7] = frame_checksum(no_payload_boolean, 7U);
    feed_service_request(&parser, no_payload_boolean,
        sizeof(no_payload_boolean));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_FRAME_BAD);
    assert(response_size == 0U && state.control_flags == 0U);

    unrelated_frame[7] = frame_checksum(unrelated_frame, 7U);
    feed_service_request(&parser, unrelated_frame, sizeof(unrelated_frame));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size) == OPENJ7_SERVICE_FRAME_IGNORED);
    assert(response_size == 0U);

    unknown_subcommand[7] = frame_checksum(unknown_subcommand, 7U);
    feed_service_request(&parser, unknown_subcommand,
        sizeof(unknown_subcommand));
    assert(openj7_service_dispatch_frame(&parser, &state,
        response, &response_size)
        == OPENJ7_SERVICE_STATUS_READY);
    assert(response_size == OPENJ7_STATUS_RESPONSE_SIZE);
    assert(response[0] == 0x83U && response[3] == 0x7FU
        && response[4] == 0x30U && response[5] == 0x25U);
    assert(response[6] == frame_checksum(response, 6U));
}

int main(void)
{
    reads_acknowledges_and_writes_each_signal();
    ignition_override_is_independent_of_signal_slots();
    rejects_unknown_commands_and_operations_without_mutation();
    models_state_only_commands();
    models_auxiliary_41_42_state_effects_without_partial_replies();
    models_0f_bit_transitions_and_boolean_reply_value();
    models_status_latch_operations();
    models_09_status_and_boolean_latch_operations();
    dispatches_valid_short_and_extended_service_requests();
    models_output_commands_01_to_04_without_hardware_io();
    models_output_commands_05_and_06_and_error_response();
    dispatches_output_control_errors_as_status_frames();
    rejects_incomplete_or_unrelated_service_frames();
    openj7_service_state_init(NULL, NULL);
    assert(openj7_service_apply_command(NULL, 'I', 0U, 0U, NULL)
        == OPENJ7_SERVICE_UNKNOWN_COMMAND);
    return 0;
}
