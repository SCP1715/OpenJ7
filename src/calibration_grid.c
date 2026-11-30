#include "openj7/calibration_grid.h"

#include <limits.h>

#define OPENJ7_SAFE_Q16_LIMIT (INT32_MAX / 2L)

typedef struct openj7_axis_position {
    size_t lower;
    uint32_t fraction_q16;
} openj7_axis_position;

static int locate_axis(const uint16_t *axis, size_t count, uint16_t input,
    openj7_axis_position *position)
{
    size_t i;

    if (axis == NULL || position == NULL || count < 2U) {
        return 0;
    }
    for (i = 1U; i < count; ++i) {
        if (axis[i] <= axis[i - 1U]) {
            return 0;
        }
    }

    if (input <= axis[0]) {
        position->lower = 0U;
        position->fraction_q16 = 0U;
        return 1;
    }
    if (input >= axis[count - 1U]) {
        position->lower = count - 2U;
        position->fraction_q16 = OPENJ7_Q16_ONE;
        return 1;
    }

    for (i = 0U; i + 1U < count; ++i) {
        if (input < axis[i + 1U]) {
            uint32_t delta = (uint32_t)(input - axis[i]);
            uint32_t span = (uint32_t)(axis[i + 1U] - axis[i]);
            position->lower = i;
            position->fraction_q16 = (delta << 16) / span;
            return 1;
        }
    }

    return 0;
}

static int convert_raw_value(uint8_t raw, int32_t scale_q16,
    int32_t offset_q16, int32_t *converted_q16)
{
    int32_t product;
    int32_t limit = (int32_t)OPENJ7_SAFE_Q16_LIMIT;

    if (converted_q16 == NULL || offset_q16 > limit || offset_q16 < -limit
        || scale_q16 > INT32_MAX / 255L
        || scale_q16 < INT32_MIN / 255L) {
        return 0;
    }

    product = (int32_t)raw * scale_q16;
    if (product > limit - offset_q16 || product < -limit - offset_q16) {
        return 0;
    }
    *converted_q16 = product + offset_q16;
    return 1;
}

static int32_t interpolate_q16(int32_t a, int32_t b, uint32_t fraction_q16)
{
    int32_t delta = b - a;
    uint32_t magnitude = delta < 0 ? (uint32_t)(-delta) : (uint32_t)delta;
    uint32_t whole = magnitude >> 16;
    uint32_t remainder = magnitude & 0xFFFFUL;
    uint32_t adjustment = whole * fraction_q16
        + ((remainder * fraction_q16) >> 16);

    return delta < 0 ? a - (int32_t)adjustment
                     : a + (int32_t)adjustment;
}

static uint8_t read_raw_cells(void *context, const uint16_t offsets[4],
    uint8_t values[4]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    const uint8_t *raw_values = (const uint8_t *)context;
    uint8_t i;

    if (raw_values == NULL) {
        return 0U;
    }
    for (i = 0U; i < 4U; ++i) {
        values[i] = raw_values[offsets[i]];
    }
    return 1U;
}

openj7_calibration_status openj7_grid_sample(const openj7_grid_view *grid,
    uint16_t x, uint16_t y, int32_t raw_scale_q16,
    int32_t raw_offset_q16, int32_t *result_q16)
{
    if (grid == NULL || grid->raw_values == NULL) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    return openj7_grid_sample_with_reader(grid, x, y, raw_scale_q16,
        raw_offset_q16, read_raw_cells, (void *)grid->raw_values, result_q16);
}

openj7_calibration_status openj7_grid_sample_with_reader(
    const openj7_grid_view *grid, uint16_t x, uint16_t y,
    int32_t raw_scale_q16, int32_t raw_offset_q16,
    openj7_grid_read_corners_fn read_cells, void *read_context,
    int32_t *result_q16)
{
    openj7_axis_position x_position;
    openj7_axis_position y_position;
    size_t columns;
    size_t i00;
    size_t i10;
    size_t i01;
    size_t i11;
    int32_t v00;
    int32_t v10;
    int32_t v01;
    int32_t v11;
    int32_t top;
    int32_t bottom;
    uint16_t offsets[4];
    uint8_t values[4];

    if (grid == NULL || read_cells == NULL || result_q16 == NULL
        || grid->columns < 2U
        || grid->columns > OPENJ7_GRID_MAX_COLUMNS || grid->rows < 2U
        || grid->rows > OPENJ7_GRID_MAX_ROWS || grid->x_axis == NULL
        || grid->y_axis == NULL) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (!locate_axis(grid->x_axis, grid->columns, x, &x_position)
        || !locate_axis(grid->y_axis, grid->rows, y, &y_position)) {
        return OPENJ7_CALIBRATION_INVALID_AXIS;
    }

    columns = grid->columns;
    i00 = y_position.lower * columns + x_position.lower;
    i10 = i00 + 1U;
    i01 = i00 + columns;
    i11 = i01 + 1U;
    offsets[0] = (uint16_t)i00;
    offsets[1] = (uint16_t)i10;
    offsets[2] = (uint16_t)i01;
    offsets[3] = (uint16_t)i11;
    if (read_cells(read_context, offsets, values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    if (!convert_raw_value(values[0], raw_scale_q16,
            raw_offset_q16, &v00)
        || !convert_raw_value(values[1], raw_scale_q16,
            raw_offset_q16, &v10)
        || !convert_raw_value(values[2], raw_scale_q16,
            raw_offset_q16, &v01)
        || !convert_raw_value(values[3], raw_scale_q16,
            raw_offset_q16, &v11)) {
        return OPENJ7_CALIBRATION_INVALID_CONVERSION;
    }

    top = interpolate_q16(v00, v10, x_position.fraction_q16);
    bottom = interpolate_q16(v01, v11, x_position.fraction_q16);
    *result_q16 = interpolate_q16(top, bottom, y_position.fraction_q16);
    return OPENJ7_CALIBRATION_OK;
}

static uint8_t read_raw_curve_values(void *context, const uint16_t offsets[2],
    uint8_t values[2]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    const uint8_t *raw_values = (const uint8_t *)context;

    if (raw_values == NULL) {
        return 0U;
    }
    values[0] = raw_values[offsets[0]];
    values[1] = raw_values[offsets[1]];
    return 1U;
}

openj7_calibration_status openj7_curve_sample(const uint16_t *axis,
    const uint8_t *raw_values, size_t count, uint16_t input,
    int32_t raw_scale_q16, int32_t raw_offset_q16, int32_t *result_q16)
{
    if (raw_values == NULL) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    return openj7_curve_sample_with_reader(axis, count, input,
        raw_scale_q16, raw_offset_q16, read_raw_curve_values,
        (void *)raw_values, result_q16);
}

openj7_calibration_status openj7_curve_sample_with_reader(const uint16_t *axis,
    size_t count, uint16_t input, int32_t raw_scale_q16,
    int32_t raw_offset_q16, openj7_curve_read_points_fn read_values,
    void *read_context, int32_t *result_q16)
{
    openj7_axis_position position;
    uint16_t offsets[2];
    uint8_t values[2];
    int32_t lower_value;
    int32_t upper_value;

    if (axis == NULL || read_values == NULL || result_q16 == NULL
        || count < 2U || count > OPENJ7_GRID_MAX_COLUMNS) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (!locate_axis(axis, count, input, &position)) {
        return OPENJ7_CALIBRATION_INVALID_AXIS;
    }
    offsets[0] = (uint16_t)position.lower;
    offsets[1] = (uint16_t)(position.lower + 1U);
    if (read_values(read_context, offsets, values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    if (!convert_raw_value(values[0], raw_scale_q16,
            raw_offset_q16, &lower_value)
        || !convert_raw_value(values[1],
            raw_scale_q16, raw_offset_q16, &upper_value)) {
        return OPENJ7_CALIBRATION_INVALID_CONVERSION;
    }

    *result_q16 = interpolate_q16(lower_value, upper_value,
        position.fraction_q16);
    return OPENJ7_CALIBRATION_OK;
}

int32_t openj7_pressure_correction_decode(uint8_t raw)
{
    return (int32_t)raw * 512L;
}
