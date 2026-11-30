#ifndef OPENJ7_KNOCK_WINDOW_H
#define OPENJ7_KNOCK_WINDOW_H

#include "openj7/event_period.h"
#include "openj7/types.h"

typedef openj7_code_cells_read_fn openj7_knock_window_read_fn;

typedef struct openj7_knock_window_indices {
    uint8_t start_index;
    uint8_t stop_index;
    uint8_t start_table_value;
    uint8_t stop_table_value;
} openj7_knock_window_indices;

/* Applies the observed index transforms to bytes already acquired by caller. */
uint8_t openj7_knock_window_prepare_values(uint8_t raw_start,
    uint8_t raw_stop,
    openj7_knock_window_indices *result);

/* Converts one 0x613C table value to the corresponding curve-table index. */
uint8_t openj7_knock_window_curve_index(uint8_t table_value);

/* Converts a knock-window table byte to the Timer0 event index. */
uint8_t openj7_knock_window_value_index(uint8_t table_value);

/* Reads and transforms the two RPM-indexed knock-window tables. */
uint8_t openj7_knock_window_prepare(uint8_t rpm_curve_index,
    openj7_knock_window_read_fn read_cells, void *read_context,
    openj7_knock_window_indices *result);

/*
 * Reconstructs the observed RAM_55 -> 0x613C -> RAM_58 index path, then
 * prepares the two knock-window indices using that derived curve index.
 */
uint8_t openj7_knock_window_prepare_from_table_index(uint8_t table_index,
    openj7_knock_window_read_fn read_cells, void *read_context,
    openj7_knock_window_indices *result);

#endif
