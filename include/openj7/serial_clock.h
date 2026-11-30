#ifndef OPENJ7_SERIAL_CLOCK_H
#define OPENJ7_SERIAL_CLOCK_H

#include "openj7/types.h"

typedef enum openj7_serial_status {
    OPENJ7_SERIAL_OK = 0,
    OPENJ7_SERIAL_INVALID_ARGUMENT,
    OPENJ7_SERIAL_OUT_OF_RANGE
} openj7_serial_status;

/* Рассчитывает делитель скорости без обращения к регистрам C509. */
openj7_serial_status openj7_serial_compute_reload(
    uint32_t oscillator_hz, uint32_t target_baud, uint16_t *reload);

#endif
