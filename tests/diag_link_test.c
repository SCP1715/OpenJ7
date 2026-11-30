#include "openj7/diag_link.h"

#include <assert.h>
#include <stddef.h>

static openj7_diag_frame_status feed_frame(
    openj7_diag_frame_parser *parser, const uint8_t *bytes, size_t length)
{
    size_t i;
    openj7_diag_frame_status status = OPENJ7_DIAG_FRAME_NEED_MORE;

    for (i = 0U; i < length; ++i) {
        status = openj7_diag_frame_feed(parser, bytes[i]);
        if (status != OPENJ7_DIAG_FRAME_NEED_MORE) {
            return status;
        }
    }
    return status;
}

static void accepts_observed_seven_byte_frame(void)
{
    static const uint8_t frame[] = {
        0x83U, 0x10U, 0x11U, 0x7FU, 0x15U, 0x77U, 0xAFU
    };
    openj7_diag_frame_parser parser;
    size_t i;

    openj7_diag_frame_parser_init(&parser);
    for (i = 0U; i + 1U < sizeof(frame); ++i) {
        assert(openj7_diag_frame_feed(&parser, frame[i])
            == OPENJ7_DIAG_FRAME_NEED_MORE);
    }
    assert(openj7_diag_frame_feed(&parser, frame[sizeof(frame) - 1U])
        == OPENJ7_DIAG_FRAME_READY);
    assert(parser.expected == sizeof(frame));
    assert(parser.received == sizeof(frame));
}

static void rejects_header_and_checksum_errors(void)
{
    static const uint8_t bad_header[] = { 0x03U, 0x10U, 0U, 0U, 0U };
    static const uint8_t bad_checksum[] = {
        0x83U, 0x10U, 0x11U, 0x7FU, 0x15U, 0x77U, 0x00U
    };
    openj7_diag_frame_parser parser;

    openj7_diag_frame_parser_init(&parser);
    assert(feed_frame(&parser, bad_header, sizeof(bad_header))
        == OPENJ7_DIAG_FRAME_BAD_HEADER);
    assert(parser.received == 0U);

    assert(feed_frame(&parser, bad_checksum, sizeof(bad_checksum))
        == OPENJ7_DIAG_FRAME_BAD_CHECKSUM);
    assert(parser.received == 0U);
}

static void rejects_frames_larger_than_receive_buffer(void)
{
    static const uint8_t oversized_header[] = { 0x80U, 0x10U, 0U, 0xFFU };
    openj7_diag_frame_parser parser;

    openj7_diag_frame_parser_init(&parser);
    assert(feed_frame(&parser, oversized_header, sizeof(oversized_header))
        == OPENJ7_DIAG_FRAME_BAD_LENGTH);
    assert(parser.received == 0U);
}

static void aborts_partial_frames_and_rearms_after_complete_frame(void)
{
    static const uint8_t frame[] = {
        0x83U, 0x10U, 0x11U, 0x7FU, 0x15U, 0x77U, 0xAFU
    };
    openj7_diag_frame_parser parser;
    uint8_t i;

    openj7_diag_frame_parser_init(&parser);
    assert(openj7_diag_frame_feed(&parser, frame[0])
        == OPENJ7_DIAG_FRAME_NEED_MORE);
    assert(openj7_diag_frame_feed(&parser, frame[1])
        == OPENJ7_DIAG_FRAME_NEED_MORE);
    openj7_diag_frame_abort(&parser);
    assert(parser.received == 0U && parser.expected == 0U);

    assert(feed_frame(&parser, frame, sizeof(frame))
        == OPENJ7_DIAG_FRAME_READY);
    openj7_diag_frame_abort(&parser);
    assert(parser.received == 0U && parser.expected == 0U);
    assert(feed_frame(&parser, frame, sizeof(frame))
        == OPENJ7_DIAG_FRAME_READY);
}

static void builds_observed_status_response(void)
{
    static const uint8_t expected[] = {
        0x83U, 0x11U, 0x10U, 0x7FU, 0x15U, 0x77U, 0xAFU
    };
    uint8_t response[OPENJ7_STATUS_RESPONSE_SIZE];
    size_t i;

    openj7_build_status_response(0x11U, 0x15U, 0x77U, response);
    for (i = 0U; i < sizeof(expected); ++i) {
        assert(response[i] == expected[i]);
    }
    openj7_build_status_response(0U, 0U, 0U, NULL);
}

static void builds_observed_extended_response(void)
{
    static const uint8_t expected[] = {
        0x84U, 0x11U, 0x10U, 0x70U, 0x12U, 0x34U, 0x56U, 0xB1U
    };
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE];
    size_t i;

    openj7_build_extended_response(0x11U, 0x12U, 0x34U, 0x56U,
        response);
    for (i = 0U; i < sizeof(expected); ++i) {
        assert(response[i] == expected[i]);
    }
    openj7_build_extended_response(0U, 0U, 0U, 0U, NULL);
}

static void decodes_separate_escape_byte_mode(void)
{
    openj7_aux_mode_stream stream;
    uint8_t value = 0U;

    openj7_aux_mode_stream_init(&stream);
    assert(openj7_aux_mode_stream_feed(&stream, 0x42U, &value)
        == OPENJ7_AUX_MODE_IGNORED);
    assert(openj7_aux_mode_stream_feed(&stream, 0xEEU, &value)
        == OPENJ7_AUX_MODE_NEED_ESCAPE_TAIL);
    assert(openj7_aux_mode_stream_feed(&stream, 0x88U, &value)
        == OPENJ7_AUX_MODE_MODE_END);
    assert(openj7_aux_mode_stream_feed(&stream, 0xEEU, &value)
        == OPENJ7_AUX_MODE_NEED_ESCAPE_TAIL);
    assert(openj7_aux_mode_stream_feed(&stream, 0x5AU, &value)
        == OPENJ7_AUX_MODE_VALUE);
    assert(value == 0x5AU);
    assert(openj7_aux_mode_stream_feed(&stream, 0x33U, &value)
        == OPENJ7_AUX_MODE_IGNORED);
    assert(openj7_aux_mode_stream_feed(NULL, 0xEEU, &value)
        == OPENJ7_AUX_MODE_IGNORED);
}

int main(void)
{
    accepts_observed_seven_byte_frame();
    rejects_header_and_checksum_errors();
    rejects_frames_larger_than_receive_buffer();
    aborts_partial_frames_and_rearms_after_complete_frame();
    builds_observed_status_response();
    builds_observed_extended_response();
    decodes_separate_escape_byte_mode();
    assert(openj7_diag_frame_feed(NULL, 0U)
        == OPENJ7_DIAG_FRAME_BAD_LENGTH);
    return 0;
}
