#ifndef OPENJ7_CODE_SPACE_H
#define OPENJ7_CODE_SPACE_H

#include "openj7/types.h"

#if defined(__C51__)
#define OPENJ7_CODE_REENTRANT reentrant
#else
#define OPENJ7_CODE_REENTRANT
#endif

typedef uint8_t (*openj7_code_cells_read_fn)(void *context,
    uint16_t base_address, const uint16_t *offsets, uint8_t count,
    uint8_t *values) OPENJ7_CODE_REENTRANT;

#endif
