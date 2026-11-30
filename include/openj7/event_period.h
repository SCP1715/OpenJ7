#ifndef OPENJ7_EVENT_PERIOD_H
#define OPENJ7_EVENT_PERIOD_H

#include "openj7/calibration_grid.h"
#include "openj7/code_space.h"

/*
 * Calculates a period from a packed map coordinate and two preselected
 * calibration indexes. The reader supplies bytes from the target code space.
 */
openj7_calibration_status event_period_calculate(uint8_t packed_speed_coordinate,
    uint8_t correction_curve_index, uint8_t interval_table_index,
    openj7_code_cells_read_fn read_cells, void *read_context,
    uint16_t *period);

#endif
