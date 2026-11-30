#ifndef OPENJ7_DIAG_LINK_H
#define OPENJ7_DIAG_LINK_H

#include "openj7/types.h"

#define OPENJ7_DIAG_FRAME_CAPACITY 128U
#define OPENJ7_STATUS_RESPONSE_SIZE 7U
#define OPENJ7_EXTENDED_RESPONSE_SIZE 8U

typedef enum openj7_diag_frame_status {
    OPENJ7_DIAG_FRAME_NEED_MORE = 0,
    OPENJ7_DIAG_FRAME_READY,
    OPENJ7_DIAG_FRAME_BAD_HEADER,
    OPENJ7_DIAG_FRAME_BAD_LENGTH,
    OPENJ7_DIAG_FRAME_BAD_CHECKSUM
} openj7_diag_frame_status;

typedef struct openj7_diag_frame_parser {
    uint8_t bytes[OPENJ7_DIAG_FRAME_CAPACITY];
    uint8_t received;
    uint8_t expected;
} openj7_diag_frame_parser;

typedef enum openj7_aux_mode_status {
    OPENJ7_AUX_MODE_IGNORED = 0,
    OPENJ7_AUX_MODE_NEED_ESCAPE_TAIL,
    OPENJ7_AUX_MODE_VALUE,
    OPENJ7_AUX_MODE_MODE_END
} openj7_aux_mode_status;

typedef struct openj7_aux_mode_stream {
    uint8_t escape_pending;
} openj7_aux_mode_stream;

void openj7_diag_frame_parser_init(openj7_diag_frame_parser *parser);

/* Discards an incomplete frame, e.g. when the UART inter-byte timer expires. */
void openj7_diag_frame_abort(openj7_diag_frame_parser *parser);

/* Feed one UART byte. A READY frame remains in parser->bytes until reset. */
openj7_diag_frame_status openj7_diag_frame_feed(
    openj7_diag_frame_parser *parser, uint8_t byte);

/* Формирует ответ состояния заданного формата диагностики. */
void openj7_build_status_response(uint8_t address, uint8_t command,
    uint8_t status,
    uint8_t response[OPENJ7_STATUS_RESPONSE_SIZE]);

/* Формирует расширенный ответ с командой, операцией и результатом. */
void openj7_build_extended_response(uint8_t address, uint8_t command,
    uint8_t operation, uint8_t result,
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE]);


/* Обрабатывает вспомогательный потоковый режим приёма. */
void openj7_aux_mode_stream_init(openj7_aux_mode_stream *stream);
openj7_aux_mode_status openj7_aux_mode_stream_feed(
    openj7_aux_mode_stream *stream, uint8_t byte, uint8_t *value);

#endif
