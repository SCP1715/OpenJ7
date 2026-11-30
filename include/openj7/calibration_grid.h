#ifndef OPENJ7_CALIBRATION_GRID_H
#define OPENJ7_CALIBRATION_GRID_H

#include <stddef.h>

#include "openj7/types.h"
#include "openj7/status.h"

#define OPENJ7_GRID_MAX_COLUMNS 32U
#define OPENJ7_GRID_MAX_ROWS 32U
#define OPENJ7_Q16_ONE 65536L

#if defined(__C51__)
#define OPENJ7_GRID_CALLBACK_REENTRANT reentrant
#else
#define OPENJ7_GRID_CALLBACK_REENTRANT
#endif

typedef struct openj7_grid_view {
    size_t columns;
    size_t rows;
    const uint16_t *x_axis;
    const uint16_t *y_axis;
    const uint8_t *raw_values;
} openj7_grid_view;

typedef uint8_t (*openj7_grid_read_corners_fn)(void *context,
    const uint16_t offsets[4], uint8_t values[4]) OPENJ7_GRID_CALLBACK_REENTRANT;
typedef uint8_t (*openj7_curve_read_points_fn)(void *context,
    const uint16_t offsets[2], uint8_t values[2]) OPENJ7_GRID_CALLBACK_REENTRANT;

/*
 * Caller-owned axes and cells must remain valid while the view is used.
 * Cells are row-major: row * columns + column.
 * Conversion parameters and results use signed Q16.16 values.
 */
openj7_calibration_status openj7_grid_sample(const openj7_grid_view *grid,
    uint16_t x, uint16_t y, int32_t raw_scale_q16,
    int32_t raw_offset_q16, int32_t *result_q16);

/* Reads the four active cell corners using one caller-owned callback. */
openj7_calibration_status openj7_grid_sample_with_reader(
    const openj7_grid_view *grid, uint16_t x, uint16_t y,
    int32_t raw_scale_q16, int32_t raw_offset_q16,
    openj7_grid_read_corners_fn read_corners, void *read_context,
    int32_t *result_q16);

/* Samples a caller-owned curve containing between two and 32 points. */
openj7_calibration_status openj7_curve_sample(const uint16_t *axis,
    const uint8_t *raw_values, size_t count, uint16_t input,
    int32_t raw_scale_q16, int32_t raw_offset_q16, int32_t *result_q16);

/* Reads the two active curve points using one caller-owned callback. */
openj7_calibration_status openj7_curve_sample_with_reader(
    const uint16_t *axis, size_t count, uint16_t input,
    int32_t raw_scale_q16, int32_t raw_offset_q16,
    openj7_curve_read_points_fn read_points, void *read_context,
    int32_t *result_q16);

/* Converts a pressure-correction byte to signed Q16.16 using 1/128 units. */
int32_t openj7_pressure_correction_decode(uint8_t raw);

#endif
