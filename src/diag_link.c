#include "openj7/diag_link.h"

static void parser_discard(openj7_diag_frame_parser *parser)
{
    parser->received = 0U;
    parser->expected = 0U;
}

void openj7_diag_frame_parser_init(openj7_diag_frame_parser *parser)
{
    if (parser != 0) {
        parser_discard(parser);
    }
}

void openj7_diag_frame_abort(openj7_diag_frame_parser *parser)
{
    openj7_diag_frame_parser_init(parser);
}

static uint16_t expected_length(const openj7_diag_frame_parser *parser)
{
    uint8_t first = parser->bytes[0];
    uint8_t length_field = (uint8_t)(first & 0x3FU);

    if (length_field != 0U) {
        return (uint16_t)length_field
            + (((first & 0x80U) != 0U) ? 4U : 2U);
    }
    if ((first & 0x80U) != 0U) {
        if (parser->received < 4U) {
            return 0U;
        }
        return (uint16_t)parser->bytes[3] + 5U;
    }
    if (parser->received < 2U) {
        return 0U;
    }
    return (uint16_t)parser->bytes[1] + 3U;
}

openj7_diag_frame_status openj7_diag_frame_feed(
    openj7_diag_frame_parser *parser, uint8_t byte)
{
    uint16_t length;
    uint16_t i;
    uint8_t checksum = 0U;

    if (parser == 0 || (parser->expected != 0U
        && parser->received >= parser->expected)) {
        return OPENJ7_DIAG_FRAME_BAD_LENGTH;
    }
    if (parser->received >= OPENJ7_DIAG_FRAME_CAPACITY) {
        parser_discard(parser);
        return OPENJ7_DIAG_FRAME_BAD_LENGTH;
    }

    parser->bytes[parser->received] = byte;
    parser->received = (uint8_t)(parser->received + 1U);

    length = expected_length(parser);
    if (length == 0U) {
        return OPENJ7_DIAG_FRAME_NEED_MORE;
    }
    if (length < 3U || length > OPENJ7_DIAG_FRAME_CAPACITY) {
        parser_discard(parser);
        return OPENJ7_DIAG_FRAME_BAD_LENGTH;
    }
    parser->expected = (uint8_t)length;

    if (parser->received < 2U) {
        return OPENJ7_DIAG_FRAME_NEED_MORE;
    }
    if ((parser->bytes[0] & 0xC0U) != 0x80U
        || parser->bytes[1] != 0x10U) {
        parser_discard(parser);
        return OPENJ7_DIAG_FRAME_BAD_HEADER;
    }
    if (parser->received < parser->expected) {
        return OPENJ7_DIAG_FRAME_NEED_MORE;
    }

    for (i = 0U; i + 1U < parser->expected; ++i) {
        checksum = (uint8_t)(checksum + parser->bytes[i]);
    }
    if (checksum != parser->bytes[parser->expected - 1U]) {
        parser_discard(parser);
        return OPENJ7_DIAG_FRAME_BAD_CHECKSUM;
    }
    return OPENJ7_DIAG_FRAME_READY;
}

void openj7_build_status_response(uint8_t address, uint8_t command,
    uint8_t status,
    uint8_t response[OPENJ7_STATUS_RESPONSE_SIZE])
{
    uint8_t i;
    uint8_t checksum = 0U;

    if (response == 0) {
        return;
    }
    response[0] = 0x83U;
    response[1] = address;
    response[2] = 0x10U;
    response[3] = 0x7FU;
    response[4] = command;
    response[5] = status;
    for (i = 0U; i < OPENJ7_STATUS_RESPONSE_SIZE - 1U; ++i) {
        checksum = (uint8_t)(checksum + response[i]);
    }
    response[6] = checksum;
}

void openj7_build_extended_response(uint8_t address, uint8_t command,
    uint8_t operation, uint8_t result,
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE])
{
    uint8_t i;
    uint8_t checksum = 0U;

    if (response == 0) {
        return;
    }
    response[0] = 0x84U;
    response[1] = address;
    response[2] = 0x10U;
    response[3] = 0x70U;
    response[4] = command;
    response[5] = operation;
    response[6] = result;
    for (i = 0U; i < OPENJ7_EXTENDED_RESPONSE_SIZE - 1U; ++i) {
        checksum = (uint8_t)(checksum + response[i]);
    }
    response[7] = checksum;
}

void openj7_aux_mode_stream_init(openj7_aux_mode_stream *stream)
{
    if (stream != 0) {
        stream->escape_pending = 0U;
    }
}

openj7_aux_mode_status openj7_aux_mode_stream_feed(
    openj7_aux_mode_stream *stream, uint8_t byte, uint8_t *value)
{
    if (stream == 0) {
        return OPENJ7_AUX_MODE_IGNORED;
    }
    if (stream->escape_pending == 0U) {
        if (byte == 0xEEU) {
            stream->escape_pending = 1U;
            return OPENJ7_AUX_MODE_NEED_ESCAPE_TAIL;
        }
        return OPENJ7_AUX_MODE_IGNORED;
    }

    stream->escape_pending = 0U;
    if (byte == 0x88U) {
        return OPENJ7_AUX_MODE_MODE_END;
    }
    if (value != 0) {
        *value = byte;
    }
    return OPENJ7_AUX_MODE_VALUE;
}
