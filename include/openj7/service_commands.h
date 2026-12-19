#ifndef OPENJ7_SERVICE_COMMANDS_H
#define OPENJ7_SERVICE_COMMANDS_H

#include "openj7/types.h"
#include "openj7/diag_link.h"

typedef enum openj7_service_result {
    OPENJ7_SERVICE_OK = 0,
    OPENJ7_SERVICE_STATE_ONLY,
    OPENJ7_SERVICE_UNKNOWN_COMMAND,
    OPENJ7_SERVICE_BAD_OPERATION,
    OPENJ7_SERVICE_STATUS_ERROR
} openj7_service_result;

typedef enum openj7_service_dispatch_status {
    OPENJ7_SERVICE_FRAME_BAD = 0,
    OPENJ7_SERVICE_FRAME_IGNORED,
    OPENJ7_SERVICE_STATE_UPDATED,
    OPENJ7_SERVICE_RESPONSE_READY,
    OPENJ7_SERVICE_COMMAND_UNKNOWN,
    OPENJ7_SERVICE_OPERATION_INVALID,
    OPENJ7_SERVICE_STATUS_READY
} openj7_service_dispatch_status;

typedef struct openj7_service_state {
    uint8_t values[6];
    uint8_t ignition_raw_advance;
    uint8_t ignition_override_active;
    uint8_t pending_flags;
    uint8_t auxiliary_mode_selector;
    uint8_t special_mode_pending;
    uint8_t auxiliary_pending_flags;
    uint8_t value_64;
    uint8_t auxiliary_control_value;
    uint8_t control_bit_a;
    uint8_t control_bit_b;
    uint8_t pending_status_bit;
    uint8_t status_latch_bits;
    uint8_t control_flags;
    uint8_t signal_status_flags;
    uint8_t runtime_flag_group;
    uint8_t control_bit_c;
    uint8_t state_byte_a;
    uint8_t state_byte_b;
    uint8_t state_byte_c;
    uint8_t port_state_bits;
    uint8_t runtime_state_flags;
    uint8_t control_bit_d;
    uint8_t event_parameter_primary;
    uint8_t event_parameter_secondary;
    uint8_t event_control_flags;
    uint8_t event_argument_first;
    uint8_t event_argument_second;
    uint8_t event_argument_flags;
} openj7_service_state;

void openj7_service_state_init(openj7_service_state *state,
    const uint8_t initial_values[6]);

/* Обрабатывает команду и изменяет модель состояния; физические выходы
 * контроллера эта функция напрямую не переключает. */
openj7_service_result openj7_service_apply_command(
    openj7_service_state *state, uint8_t command, uint8_t operation,
    uint8_t input_value, uint8_t *result_value);

/*
 * Dispatches a validated 0x30 extended-service request from a received frame.
 * Команды без определённого формата ответа возвращаются как STATE_UPDATED.
 */
openj7_service_dispatch_status openj7_service_dispatch_frame(
    const openj7_diag_frame_parser *frame,
    openj7_service_state *state,
    uint8_t response[OPENJ7_EXTENDED_RESPONSE_SIZE],
    uint8_t *response_size);

#endif
