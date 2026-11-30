#ifndef OPENJ7_BYTE_STEP_H
#define OPENJ7_BYTE_STEP_H

#include "openj7/types.h"

typedef struct {
    uint8_t next_value;
    uint8_t carry_out;
} openj7_byte_step_result_t;

/* Название описывает только локальное преобразование байта, не режим ЭБУ. */
openj7_byte_step_result_t openj7_byte_step(
    uint8_t previous_value, uint8_t control_bit);

#endif
