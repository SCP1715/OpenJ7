#include "openj7/table_lookup.h"
#include "openj7/byte_interpolation.h"

static uint8_t read_table_cells(void *context, const uint16_t offsets[4],
    uint8_t values[4]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    const uint8_t *cells = (const uint8_t *)context;
    uint8_t i;

    if (cells == 0) {
        return 0U;
    }
    for (i = 0U; i < 4U; ++i) {
        values[i] = cells[offsets[i]];
    }
    return 1U;
}

static uint8_t read_curve_cells(void *context, const uint16_t offsets[2],
    uint8_t values[2]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    const uint8_t *cells = (const uint8_t *)context;

    if (cells == 0) {
        return 0U;
    }
    values[0] = cells[offsets[0]];
    values[1] = cells[offsets[1]];
    return 1U;
}

static openj7_calibration_status sample(uint8_t columns, uint8_t rows,
    uint8_t x, uint8_t fx, uint8_t y, uint8_t fy,
    openj7_table_read_corners_fn read_cells, void *read_context,
    uint8_t *result, uint16_t *weighted_sum_result)
{
    uint8_t x_next;
    uint8_t y_next;
    uint16_t offsets[4];
    uint8_t values[4];
    uint16_t x0_weight;
    uint16_t x1_weight;
    uint16_t y0_weight;
    uint16_t y1_weight;
    uint16_t weighted_sum;

    if (read_cells == 0 || (result == 0 && weighted_sum_result == 0)) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (x >= columns || y >= rows
        || (x + 1U >= columns && fx != 0U)
        || (y + 1U >= rows && fy != 0U)) {
        return OPENJ7_CALIBRATION_INVALID_AXIS;
    }

    x_next = (uint8_t)(x + (fx != 0U ? 1U : 0U));
    y_next = (uint8_t)(y + (fy != 0U ? 1U : 0U));
    offsets[0] = (uint16_t)((uint16_t)y * columns + x);
    offsets[1] = (uint16_t)((uint16_t)y * columns + x_next);
    offsets[2] = (uint16_t)((uint16_t)y_next * columns + x);
    offsets[3] = (uint16_t)((uint16_t)y_next * columns + x_next);
    if (read_cells(read_context, offsets, values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }

    x0_weight = (uint16_t)(16U - fx);
    x1_weight = fx;
    y0_weight = (uint16_t)(16U - fy);
    y1_weight = fy;
    weighted_sum = (uint16_t)values[0] * x0_weight * y0_weight
        + (uint16_t)values[1] * x1_weight * y0_weight
        + (uint16_t)values[2] * x0_weight * y1_weight
        + (uint16_t)values[3] * x1_weight * y1_weight;
    if (result != 0) {
        *result = (uint8_t)(weighted_sum >> 8);
    }
    if (weighted_sum_result != 0) {
        *weighted_sum_result = weighted_sum;
    }
    return OPENJ7_CALIBRATION_OK;
}

static openj7_calibration_status sample_memory(const uint8_t *cells, uint8_t columns,
    uint8_t rows, uint8_t x, uint8_t fx, uint8_t y, uint8_t fy,
    uint8_t *result)
{
    if (cells == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    return sample(columns, rows, x, fx, y, fy, read_table_cells,
        (void *)cells, result, 0);
}

openj7_calibration_status openj7_table16_sample_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_cells, void *read_context,
    uint8_t *result)
{
    return sample(16U, 16U, (uint8_t)(packed_x >> 4),
        (uint8_t)(packed_x & 0x0FU), (uint8_t)(packed_y >> 4),
        (uint8_t)(packed_y & 0x0FU), read_cells, read_context, result, 0);
}

openj7_calibration_status openj7_table16_weighted_sum_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_cells, void *read_context,
    uint16_t *weighted_sum)
{
    return sample(16U, 16U, (uint8_t)(packed_x >> 4),
        (uint8_t)(packed_x & 0x0FU), (uint8_t)(packed_y >> 4),
        (uint8_t)(packed_y & 0x0FU), read_cells, read_context, 0,
        weighted_sum);
}

openj7_calibration_status openj7_table32_sample_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_cells, void *read_context,
    uint8_t *result)
{
    return sample(32U, 32U, (uint8_t)(packed_x >> 3),
        (uint8_t)((packed_x & 0x07U) << 1), (uint8_t)(packed_y >> 3),
        (uint8_t)((packed_y & 0x07U) << 1), read_cells, read_context,
        result, 0);
}

openj7_calibration_status openj7_table32x16_sample_packed_with_reader(
    uint8_t packed_x, uint8_t packed_y,
    openj7_table_read_corners_fn read_cells, void *read_context,
    uint8_t *result)
{
    return sample(32U, 16U, (uint8_t)(packed_x >> 3),
        (uint8_t)((packed_x & 0x07U) << 1),
        (uint8_t)(packed_y >> 4), (uint8_t)(packed_y & 0x0FU),
        read_cells, read_context, result, 0);
}

openj7_calibration_status openj7_table16_sample_packed(const uint8_t *cells,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result)
{
    return sample_memory(cells, 16U, 16U, (uint8_t)(packed_x >> 4),
        (uint8_t)(packed_x & 0x0FU), (uint8_t)(packed_y >> 4),
        (uint8_t)(packed_y & 0x0FU), result);
}

openj7_calibration_status openj7_table32_sample_packed(const uint8_t *cells,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result)
{
    return sample_memory(cells, 32U, 32U, (uint8_t)(packed_x >> 3),
        (uint8_t)((packed_x & 0x07U) << 1), (uint8_t)(packed_y >> 3),
        (uint8_t)((packed_y & 0x07U) << 1), result);
}

openj7_calibration_status openj7_table32x16_sample_packed(const uint8_t *cells,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result)
{
    return sample_memory(cells, 32U, 16U, (uint8_t)(packed_x >> 3),
        (uint8_t)((packed_x & 0x07U) << 1), (uint8_t)(packed_y >> 4),
        (uint8_t)(packed_y & 0x0FU), result);
}

openj7_calibration_status openj7_curve32_sample_packed_with_reader(
    uint8_t packed_input, openj7_curve_read_neighbors_fn read_values,
    void *read_context, uint8_t *result)
{
    uint8_t index = (uint8_t)(packed_input >> 3);
    uint8_t fraction = (uint8_t)((packed_input & 0x07U) << 5);
    uint16_t offsets[2];
    uint8_t values[2];

    if (read_values == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (index >= 31U && fraction != 0U) {
        return OPENJ7_CALIBRATION_INVALID_AXIS;
    }
    offsets[0] = index;
    offsets[1] = (uint16_t)(index + (fraction != 0U ? 1U : 0U));
    if (read_values(read_context, offsets, values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    *result = openj7_interpolate_byte_pair_floor(values[0], values[1],
        fraction);
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_curve32_sample_packed(const uint8_t *cells,
    uint8_t packed_input, uint8_t *result)
{
    if (cells == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    return openj7_curve32_sample_packed_with_reader(packed_input,
        read_curve_cells, (void *)cells, result);
}

openj7_calibration_status openj7_curve_step5_sample_with_reader(size_t count,
    uint8_t input, openj7_curve_read_neighbors_fn read_values,
    void *read_context, uint8_t *result)
{
    uint8_t index = (uint8_t)(input / 5U);
    uint8_t remainder = (uint8_t)(input % 5U);
    uint8_t fraction = (uint8_t)(remainder * 51U);
    uint16_t offsets[2];
    uint8_t values[2];

    if (read_values == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (count < 38U) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (index > 36U) {
        index = 36U;
    }
    offsets[0] = index;
    offsets[1] = (uint16_t)(index + (fraction != 0U ? 1U : 0U));
    if (read_values(read_context, offsets, values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    *result = openj7_interpolate_byte_pair(values[0], values[1], fraction);
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_curve_step5_sample(const uint8_t *cells,
    size_t count, uint8_t input, uint8_t *result)
{
    if (cells == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    return openj7_curve_step5_sample_with_reader(count, input,
        read_curve_cells, (void *)cells, result);
}
