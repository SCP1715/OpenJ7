#ifndef OPENJ7_C509_CODE_READ_H
#define OPENJ7_C509_CODE_READ_H

#include "openj7/code_space.h"
#include "openj7/calibration_ram.h"

/*
 * Reads byte offsets through the C509 code address space. This is not an
 * M29F200 driver and does not select or validate a physical flash bank.
 */
uint8_t openj7_c509_code_read_cells(void *context, uint16_t base_address,
    const uint16_t *offsets, uint8_t count, uint8_t *values)
    OPENJ7_CODE_REENTRANT;

/*
 * Calibration-source callback for copying bytes from the currently selected
 * C509 code bank. It does not select or lock a bank; startup/callers must keep
 * P6.0 stable for the complete read. Host builds fail closed.
 */
uint8_t openj7_c509_code_read_source(
    const openj7_calibration_source_read_request *request)
    OPENJ7_REENTRANT;

#endif
