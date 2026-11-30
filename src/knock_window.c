#include "openj7/knock_window.h"

uint8_t openj7_knock_window_value_index(uint8_t table_value)
{
    uint8_t bounded = table_value;

    if (bounded >= 0x1EU) {
        bounded = 0x1DU;
    }
    if (bounded < 0x0BU) {
        bounded = (uint8_t)(bounded + 0x1EU);
    }
    return (uint8_t)(bounded - 0x0BU);
}

static uint8_t transform_curve_index(uint8_t table_value)
{
    uint8_t adjusted = (uint8_t)(table_value + 4U);
    uint8_t swapped = (uint8_t)((uint8_t)(adjusted << 4U)
        | (adjusted >> 4U));

    return (uint8_t)((uint8_t)(swapped << 1U)
        | (uint8_t)(swapped >> 7U)) & 0x1FU;
}

uint8_t openj7_knock_window_curve_index(uint8_t table_value)
{
    return transform_curve_index(table_value);
}

uint8_t openj7_knock_window_prepare_values(uint8_t raw_start,
    uint8_t raw_stop,
    openj7_knock_window_indices *result)
{
    openj7_knock_window_indices pending;

    if (result == 0) {
        return 0U;
    }
    pending.start_table_value = raw_start;
    pending.stop_table_value = raw_stop;
    pending.start_index = openj7_knock_window_value_index(raw_start);
    pending.stop_index = openj7_knock_window_value_index(raw_stop);
    *result = pending;
    return 1U;
}

#if !defined(__SDCC_mcs51)
uint8_t openj7_knock_window_prepare(uint8_t rpm_curve_index,
    openj7_knock_window_read_fn read_cells, void *read_context,
    openj7_knock_window_indices *result)
{
    uint16_t offset = rpm_curve_index;
    uint8_t raw_start;
    uint8_t raw_stop;
    if (read_cells == 0 || result == 0) {
        return 0U;
    }

    if (read_cells(read_context, 0x65D3U, &offset, 1U, &raw_start) == 0U
        || read_cells(read_context, 0x65F3U, &offset, 1U, &raw_stop) == 0U) {
        return 0U;
    }

    return openj7_knock_window_prepare_values(raw_start, raw_stop, result);
}

uint8_t openj7_knock_window_prepare_from_table_index(uint8_t table_index,
    openj7_knock_window_read_fn read_cells, void *read_context,
    openj7_knock_window_indices *result)
{
    uint16_t offset = table_index;
    uint8_t table_value;
    uint8_t curve_index;

    if (read_cells == 0 || result == 0
        || read_cells(read_context, 0x613CU, &offset, 1U, &table_value)
            == 0U) {
        return 0U;
    }
    curve_index = transform_curve_index(table_value);
    return openj7_knock_window_prepare(curve_index, read_cells, read_context,
        result);
}
#endif
