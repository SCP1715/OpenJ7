#include "openj7/event_period.h"

#include "openj7/math_primitives.h"
#include "openj7/table_lookup.h"

typedef struct event_grid_read_context {
    openj7_code_cells_read_fn read_cells;
    void *read_context;
} event_grid_read_context;

static uint8_t read_event_grid_points(void *context,
    const uint16_t offsets[4], uint8_t values[4])
    OPENJ7_GRID_CALLBACK_REENTRANT
{
    event_grid_read_context *reader = (event_grid_read_context *)context;

    return reader->read_cells(reader->read_context, 0x9BC7U, offsets,
        4U, values);
}

openj7_calibration_status event_period_calculate(uint8_t packed_speed_coordinate,
    uint8_t correction_curve_index, uint8_t interval_table_index,
    openj7_code_cells_read_fn read_cells, void *read_context,
    uint16_t *period)
{
    uint16_t coordinate_offset[4];
    uint16_t interval_offsets[4];
    uint8_t coordinate_values[4];
    uint8_t interval_values[4];
    uint8_t correction_coordinate;
    uint8_t correction;
    uint16_t base_interval;
    event_grid_read_context map_reader;
    openj7_calibration_status status;

    if (read_cells == 0 || period == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    coordinate_offset[0] = correction_curve_index;
    if (read_cells(read_context, 0x7208U, coordinate_offset, 1U,
            coordinate_values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    correction_coordinate = coordinate_values[0];

    map_reader.read_cells = read_cells;
    map_reader.read_context = read_context;
    status = openj7_table16_sample_packed_with_reader(
        packed_speed_coordinate, correction_coordinate,
        read_event_grid_points, &map_reader, &correction);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }

    interval_offsets[0] = (uint16_t)(interval_table_index & 0xFEU);
    interval_offsets[1] = (uint16_t)(interval_offsets[0] + 1U);
    if (read_cells(read_context, 0x7BC7U, interval_offsets, 2U,
            interval_values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    base_interval = (uint16_t)(interval_values[0]
        | ((uint16_t)interval_values[1] << 8));

    *period = openj7_scale_event_interval(base_interval, correction);
    return OPENJ7_CALIBRATION_OK;
}
