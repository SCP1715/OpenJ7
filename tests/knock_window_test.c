#include "openj7/knock_window.h"

#include <stdio.h>
#include <string.h>

typedef struct read_fixture {
    uint8_t start_value;
    uint8_t stop_value;
    uint8_t read_count;
    uint8_t fail_on_read;
    uint8_t invalid_request;
} read_fixture;

typedef struct index_path_fixture {
    uint8_t table_index;
    uint8_t table_value;
    uint8_t start_value;
    uint8_t stop_value;
    uint8_t read_count;
    uint8_t fail_on_read;
    uint8_t invalid_request;
} index_path_fixture;

static uint8_t read_cells(void *context, uint16_t base_address,
    const uint16_t *offsets, uint8_t count, uint8_t *values)
{
    read_fixture *fixture = (read_fixture *)context;
    uint8_t current = fixture->read_count++;

    if (offsets == 0 || values == 0 || count != 1U
        || (current == 0U && base_address != 0x65D3U)
        || (current == 1U && base_address != 0x65F3U)
        || offsets[0] != 17U) {
        fixture->invalid_request = 1U;
        return 0U;
    }
    if (fixture->fail_on_read == (uint8_t)(current + 1U)) {
        return 0U;
    }
    values[0] = current == 0U ? fixture->start_value : fixture->stop_value;
    return 1U;
}

static uint8_t expected_index(uint8_t value)
{
    if (value >= 0x1EU) {
        value = 0x1DU;
    }
    return value < 0x0BU ? (uint8_t)(value + 0x13U)
                         : (uint8_t)(value - 0x0BU);
}

static uint8_t read_index_path(void *context, uint16_t base_address,
    const uint16_t *offsets, uint8_t count, uint8_t *values)
{
    index_path_fixture *fixture = (index_path_fixture *)context;
    uint8_t current = fixture->read_count++;
    uint8_t curve_index = (uint8_t)(fixture->table_value + 4U) >> 3U;

    if (offsets == 0 || values == 0 || count != 1U
        || (current == 0U && (base_address != 0x613CU
            || offsets[0] != fixture->table_index))
        || (current == 1U && (base_address != 0x65D3U
            || offsets[0] != curve_index))
        || (current == 2U && (base_address != 0x65F3U
            || offsets[0] != curve_index))
        || current > 2U) {
        fixture->invalid_request = 1U;
        return 0U;
    }
    if (fixture->fail_on_read == (uint8_t)(current + 1U)) {
        return 0U;
    }
    if (current == 0U) {
        values[0] = fixture->table_value;
    }
    else if (current == 1U) {
        values[0] = fixture->start_value;
    }
    else {
        values[0] = fixture->stop_value;
    }
    return 1U;
}

int main(void)
{
    uint16_t value;

    for (value = 0U; value <= 0xFFU; ++value) {
        openj7_knock_window_indices result;
        uint8_t curve_index = openj7_knock_window_curve_index((uint8_t)value);

        if (curve_index != (uint8_t)(((value + 4U) >> 3U) & 0x1FU)
            || openj7_knock_window_prepare_values((uint8_t)value,
                (uint8_t)value, &result) == 0U
            || result.start_index != expected_index((uint8_t)value)
            || result.stop_index != expected_index((uint8_t)value)) {
            fputs("knock-window acquired-value transform failed\n", stderr);
            return 1;
        }
    }

    for (value = 0U; value <= 0xFFU; ++value) {
        read_fixture fixture = {0U, (uint8_t)value, 0U, 0U, 0U};
        openj7_knock_window_indices result;
        memset(&result, 0xA5, sizeof(result));
        fixture.start_value = (uint8_t)value;

        if (openj7_knock_window_prepare(17U, read_cells, &fixture,
                &result) == 0U
            || fixture.read_count != 2U || fixture.invalid_request != 0U
            || result.start_table_value != (uint8_t)value
            || result.stop_table_value != (uint8_t)value
            || result.start_index != expected_index((uint8_t)value)
            || result.stop_index != expected_index((uint8_t)value)) {
            fputs("knock-window RPM-index mapping failed\n", stderr);
            return 1;
        }
    }

    for (value = 0U; value <= 0xFFU; ++value) {
        index_path_fixture fixture = {(uint8_t)value, (uint8_t)value,
            0x1DU, 0x12U, 0U, 0U, 0U};
        openj7_knock_window_indices result;

        memset(&result, 0xA5, sizeof(result));
        if (openj7_knock_window_prepare_from_table_index((uint8_t)value,
                read_index_path, &fixture, &result) == 0U
            || fixture.read_count != 3U || fixture.invalid_request != 0U
            || result.start_table_value != 0x1DU
            || result.stop_table_value != 0x12U
            || result.start_index != expected_index(0x1DU)
            || result.stop_index != expected_index(0x12U)) {
            fputs("knock-window RAM_55/RAM_58 index path failed\n", stderr);
            return 1;
        }
    }

    {
        uint8_t failure;
        for (failure = 1U; failure <= 3U; ++failure) {
            index_path_fixture fixture = {0x29U, 0xABU, 0x0AU, 0x1DU,
                0U, failure, 0U};
            openj7_knock_window_indices result;
            openj7_knock_window_indices before;
            memset(&result, 0x5A, sizeof(result));
            before = result;

            if (openj7_knock_window_prepare_from_table_index(0x29U,
                    read_index_path, &fixture, &result) != 0U
                || memcmp(&result, &before, sizeof(result)) != 0) {
                fputs("knock-window index path published partial data\n",
                    stderr);
                return 1;
            }
        }
    }

    {
        uint8_t failure;
        for (failure = 1U; failure <= 2U; ++failure) {
            read_fixture fixture = {0x0AU, 0x1DU, 0U, failure, 0U};
            openj7_knock_window_indices result;
            openj7_knock_window_indices before;
            memset(&result, 0x5A, sizeof(result));
            before = result;

            if (openj7_knock_window_prepare(17U, read_cells, &fixture,
                    &result) != 0U
                || memcmp(&result, &before, sizeof(result)) != 0) {
                fputs("knock-window read failure published partial data\n",
                    stderr);
                return 1;
            }
        }
    }

    puts("knock-window table mapping tests passed");
    return 0;
}
