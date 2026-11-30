#ifndef OPENJ7_MAP16_WINDOW_H
#define OPENJ7_MAP16_WINDOW_H

#include "openj7/calibration_grid.h"

/* Maps a 16x16 cell offset onto the C509's fixed external-memory window. */
uint16_t openj7_map16_window_address(uint8_t cell_offset);

/* Reads four cells from the fixed window; the callback context must be NULL. */
uint8_t openj7_c509_read_map16_window_corners(void *context,
    const uint16_t offsets[4], uint8_t values[4])
    OPENJ7_GRID_CALLBACK_REENTRANT;

#endif
