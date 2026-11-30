#include "openj7/table_lookup.h"

#include <assert.h>

static uint8_t read_cells(void *context, const uint16_t offsets[4],
    uint8_t values[4])
{
    const uint8_t *cells = (const uint8_t *)context;

    for (unsigned int i = 0U; i < 4U; ++i) {
        values[i] = cells[offsets[i]];
    }
    return 1U;
}

static uint16_t reference_sum(const uint8_t *cells,
    uint8_t packed_x, uint8_t packed_y)
{
    unsigned int x = packed_x >> 4;
    unsigned int fx = packed_x & 0x0FU;
    unsigned int y = packed_y >> 4;
    unsigned int fy = packed_y & 0x0FU;
    unsigned int x1 = x + (fx != 0U ? 1U : 0U);
    unsigned int y1 = y + (fy != 0U ? 1U : 0U);
    unsigned int sum = (unsigned int)cells[y * 16U + x]
            * (16U - fx) * (16U - fy)
        + (unsigned int)cells[y * 16U + x1] * fx * (16U - fy)
        + (unsigned int)cells[y1 * 16U + x] * (16U - fx) * fy
        + (unsigned int)cells[y1 * 16U + x1] * fx * fy;

    return (uint16_t)sum;
}

int main(void)
{
    uint8_t cells[OPENJ7_MAP16_CELL_COUNT];
    for (unsigned int i = 0U; i < OPENJ7_MAP16_CELL_COUNT; ++i) {
        cells[i] = (uint8_t)(i * 73U + (i >> 2) * 19U);
    }

    for (unsigned int packed_x = 0U; packed_x <= 0xF0U; ++packed_x) {
        for (unsigned int packed_y = 0U; packed_y <= 0xF0U; ++packed_y) {
            uint16_t actual = 0U;
            uint8_t normalized = 0U;
            assert(openj7_table16_weighted_sum_packed_with_reader(
                (uint8_t)packed_x, (uint8_t)packed_y, read_cells, cells,
                &actual) == OPENJ7_CALIBRATION_OK);
            assert(actual == reference_sum(cells, (uint8_t)packed_x,
                (uint8_t)packed_y));
            assert(openj7_table16_sample_packed_with_reader(
                (uint8_t)packed_x, (uint8_t)packed_y, read_cells, cells,
                &normalized) == OPENJ7_CALIBRATION_OK);
            assert(normalized == (uint8_t)(actual >> 8));
        }
    }

    assert(openj7_table16_weighted_sum_packed_with_reader(0U, 0U, 0, cells,
        0) == OPENJ7_CALIBRATION_INVALID_ARGUMENT);
    return 0;
}
