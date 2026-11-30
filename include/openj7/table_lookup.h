#ifndef OPENJ7_TABLE_LOOKUP_H
#define OPENJ7_TABLE_LOOKUP_H

#include "openj7/calibration_grid.h"

#define OPENJ7_MAP16_CELL_COUNT 256U
#define OPENJ7_MAP32_CELL_COUNT 1024U
#define OPENJ7_MAP32X16_CELL_COUNT 512U

typedef uint8_t (*openj7_table_read_corners_fn)(void *context,
    const uint16_t offsets[4], uint8_t values[4])
    OPENJ7_GRID_CALLBACK_REENTRANT;
typedef uint8_t (*openj7_curve_read_neighbors_fn)(void *context,
    const uint16_t offsets[2], uint8_t values[2])
    OPENJ7_GRID_CALLBACK_REENTRANT;

/* Packed coordinates are decoded into neighboring cells and interpolation weights. */
openj7_calibration_status openj7_table16_sample_packed(
    const uint8_t *cells, uint8_t packed_x, uint8_t packed_y,
    uint8_t *result);
openj7_calibration_status openj7_table32_sample_packed(
    const uint8_t *cells, uint8_t packed_x, uint8_t packed_y,
    uint8_t *result);
openj7_calibration_status openj7_table32x16_sample_packed(
    const uint8_t *cells, uint8_t packed_x, uint8_t packed_y,
    uint8_t *result);

openj7_calibration_status openj7_curve32_sample_packed(
    const uint8_t *cells, uint8_t packed_input, uint8_t *result);

openj7_calibration_status openj7_table16_sample_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_corners, void *read_context,
    uint8_t *result);
openj7_calibration_status openj7_table16_weighted_sum_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_corners, void *read_context,
    uint16_t *weighted_sum);
openj7_calibration_status openj7_table32_sample_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_corners, void *read_context,
    uint8_t *result);
openj7_calibration_status openj7_table32x16_sample_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_corners, void *read_context,
    uint8_t *result);
openj7_calibration_status openj7_curve32_sample_packed_with_reader(
    uint8_t packed_input, openj7_curve_read_neighbors_fn read_neighbors,
    void *read_context, uint8_t *result);

openj7_calibration_status openj7_curve_step5_sample(
    const uint8_t *cells, size_t count, uint8_t input, uint8_t *result);
openj7_calibration_status openj7_curve_step5_sample_with_reader(
    size_t count, uint8_t input,
    openj7_curve_read_neighbors_fn read_neighbors,
    void *read_context, uint8_t *result);

#endif
