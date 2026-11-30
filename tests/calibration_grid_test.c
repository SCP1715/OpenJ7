#include "openj7/calibration_grid.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void require_q16(int32_t actual, int32_t expected, const char *message)
{
    if (actual != expected) {
        fprintf(stderr, "%s: expected Q16.16 %ld, got %ld\n", message,
            (long)expected, (long)actual);
        exit(EXIT_FAILURE);
    }
}

static void require_status(openj7_calibration_status actual,
    openj7_calibration_status expected, const char *message)
{
    if (actual != expected) {
        fprintf(stderr, "%s: expected status %d, got %d\n", message,
            (int)expected, (int)actual);
        exit(EXIT_FAILURE);
    }
}

static openj7_grid_view make_linear_grid(void)
{
    static uint16_t x_axis[16];
    static uint16_t y_axis[16];
    static uint8_t values[16 * 16];
    openj7_grid_view grid = {0};
    size_t x;
    size_t y;

    grid.columns = 16U;
    grid.rows = 16U;
    grid.x_axis = x_axis;
    grid.y_axis = y_axis;
    grid.raw_values = values;
    for (x = 0U; x < grid.columns; ++x) {
        x_axis[x] = (uint16_t)(2U * x);
    }
    for (y = 0U; y < grid.rows; ++y) {
        y_axis[y] = (uint16_t)(2U * y);
        for (x = 0U; x < grid.columns; ++x) {
            values[y * grid.columns + x] = (uint8_t)(x + 2U * y);
        }
    }
    return grid;
}

static openj7_grid_view make_pressure_grid(void)
{
    static uint16_t x_axis[32];
    static uint16_t y_axis[32];
    static uint8_t values[32 * 32];
    openj7_grid_view grid = {0};
    size_t i;

    grid.columns = 32U;
    grid.rows = 32U;
    grid.x_axis = x_axis;
    grid.y_axis = y_axis;
    grid.raw_values = values;
    for (i = 0U; i < 32U; ++i) {
        x_axis[i] = (uint16_t)(600U + 100U * i);
        y_axis[i] = (uint16_t)(200U + 25U * i);
    }
    for (i = 0U; i < 1024U; ++i) {
        values[i] = 0x80U;
    }
    values[10U * 32U + 20U] = 0xFFU;
    return grid;
}

static openj7_grid_view make_wide_grid(void)
{
    static uint16_t x_axis[32];
    static uint16_t y_axis[16];
    static uint8_t values[32 * 16];
    openj7_grid_view grid = {0};
    size_t x;
    size_t y;

    grid.columns = 32U;
    grid.rows = 16U;
    grid.x_axis = x_axis;
    grid.y_axis = y_axis;
    grid.raw_values = values;
    for (x = 0U; x < grid.columns; ++x) {
        x_axis[x] = (uint16_t)(2U * x);
    }
    for (y = 0U; y < grid.rows; ++y) {
        y_axis[y] = (uint16_t)(2U * y);
        for (x = 0U; x < grid.columns; ++x) {
            values[y * grid.columns + x] = (uint8_t)y;
        }
    }
    return grid;
}

int main(void)
{
    openj7_grid_view grid = make_linear_grid();
    openj7_grid_view pressure = make_pressure_grid();
    openj7_grid_view wide = make_wide_grid();
    uint16_t invalid_x_axis[16];
    static const uint16_t curve_axis[4] = {0U, 10U, 20U, 40U};
    static const uint8_t curve_values[4] = {10U, 30U, 50U, 90U};
    static const uint16_t invalid_curve_axis[3] = {0U, 20U, 10U};
    int32_t result_q16 = 0;

    require_status(openj7_grid_sample(&grid, 6U, 8U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_OK, "grid point status");
    require_q16(result_q16, 11L * OPENJ7_Q16_ONE, "grid point");
    require_status(openj7_grid_sample(&grid, 7U, 9U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_OK, "bilinear interpolation status");
    require_q16(result_q16, 25L * OPENJ7_Q16_ONE / 2L,
        "bilinear interpolation");
    require_status(openj7_grid_sample(&grid, 0U, 8U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_OK, "lower endpoint status");
    require_q16(result_q16, 8L * OPENJ7_Q16_ONE, "lower-axis clamp");
    require_status(openj7_grid_sample(&grid, 100U, 8U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_OK, "upper endpoint status");
    require_q16(result_q16, 23L * OPENJ7_Q16_ONE, "upper-axis clamp");
    require_status(openj7_grid_sample(&grid, 6U, 8U, OPENJ7_Q16_ONE / 2L,
                          -OPENJ7_Q16_ONE, &result_q16),
        OPENJ7_CALIBRATION_OK, "raw conversion status");
    require_q16(result_q16, 9L * OPENJ7_Q16_ONE / 2L,
        "raw-value scale and offset");

    memcpy(invalid_x_axis, grid.x_axis, sizeof(invalid_x_axis));
    invalid_x_axis[7] = invalid_x_axis[6];
    grid.x_axis = invalid_x_axis;
    require_status(openj7_grid_sample(&grid, 2U, 2U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_INVALID_AXIS, "non-monotonic axis rejection");
    grid = make_linear_grid();
    require_status(openj7_grid_sample(&grid, 2U, 2U, INT32_MAX, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_INVALID_CONVERSION, "out-of-range scale rejection");

    require_status(openj7_grid_sample(&wide, 49U, 15U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_OK, "32x16 surface status");
    require_q16(result_q16, 15L * OPENJ7_Q16_ONE / 2L,
        "32x16 surface interpolation");
    require_status(openj7_grid_sample(&pressure, 2500U, 450U,
                          OPENJ7_Q16_ONE / 128L, 0, &result_q16),
        OPENJ7_CALIBRATION_OK, "32x32 pressure map status");
    require_q16(result_q16, OPENJ7_Q16_ONE,
        "32x32 pressure-map Q7 coefficient");
    require_q16(openj7_pressure_correction_decode(0xFFU),
        255L * OPENJ7_Q16_ONE / 128L, "pressure-map raw decoder");
    require_status(openj7_curve_sample(curve_axis, curve_values, 4U, 15U,
                          OPENJ7_Q16_ONE, 0L, &result_q16),
        OPENJ7_CALIBRATION_OK, "curve interpolation status");
    require_q16(result_q16, 40L * OPENJ7_Q16_ONE,
        "curve interpolation");
    require_status(openj7_curve_sample(curve_axis, curve_values, 4U, 0U,
                          OPENJ7_Q16_ONE, 0L, &result_q16),
        OPENJ7_CALIBRATION_OK, "curve lower clamp status");
    require_q16(result_q16, 10L * OPENJ7_Q16_ONE, "curve lower clamp");
    require_status(openj7_curve_sample(curve_axis, curve_values, 4U, 50U,
                          OPENJ7_Q16_ONE, 0L, &result_q16),
        OPENJ7_CALIBRATION_OK, "curve upper clamp status");
    require_q16(result_q16, 90L * OPENJ7_Q16_ONE, "curve upper clamp");
    require_status(openj7_curve_sample(invalid_curve_axis, curve_values, 3U,
                          15U, OPENJ7_Q16_ONE, 0L, &result_q16),
        OPENJ7_CALIBRATION_INVALID_AXIS, "curve non-monotonic axis rejection");
    require_status(openj7_curve_sample(curve_axis, curve_values, 4U, 15U,
                          INT32_MAX, 0L, &result_q16),
        OPENJ7_CALIBRATION_INVALID_CONVERSION, "curve conversion overflow rejection");
    require_status(openj7_grid_sample(NULL, 1U, 1U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_INVALID_ARGUMENT, "null grid rejection");
    require_status(openj7_curve_sample(NULL, curve_values, 4U, 15U,
                          OPENJ7_Q16_ONE, 0L, &result_q16),
        OPENJ7_CALIBRATION_INVALID_ARGUMENT, "null curve axis rejection");
    grid = make_linear_grid();
    grid.raw_values = NULL;
    require_status(openj7_grid_sample(&grid, 1U, 1U, OPENJ7_Q16_ONE, 0,
                          &result_q16),
        OPENJ7_CALIBRATION_INVALID_ARGUMENT, "null cell storage rejection");

    return EXIT_SUCCESS;
}
