#include "openj7/knock_window_c509.h"

#include "openj7/c509_code_read.h"
#include "openj7/timer0_event_c509.h"

uint8_t openj7_knock_window_initialize_values_c509(uint8_t raw_start,
    uint8_t raw_stop)
{
    return openj7_timer0_event_c509_set_indices(
        openj7_knock_window_value_index(raw_start),
        openj7_knock_window_value_index(raw_stop));
}

uint8_t openj7_knock_window_initialize_code_c509(uint8_t table_index)
{
    uint16_t offset = table_index;
    uint8_t table_value;
    uint8_t curve_index;
    uint8_t raw_start;
    uint8_t raw_stop;

    if (openj7_c509_code_read_cells(0, 0x613CU, &offset, 1U,
            &table_value) == 0U) {
        return 0U;
    }
    curve_index = openj7_knock_window_curve_index(table_value);
    offset = curve_index;
    if (openj7_c509_code_read_cells(0, 0x65D3U, &offset, 1U,
            &raw_start) == 0U
        || openj7_c509_code_read_cells(0, 0x65F3U, &offset, 1U,
            &raw_stop) == 0U) {
        return 0U;
    }
    return openj7_knock_window_initialize_values_c509(raw_start, raw_stop);
}
