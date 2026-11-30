#include "openj7/event_period.h"

#include "openj7/math_primitives.h"
#include "openj7/table_lookup.h"

#include <assert.h>
#include <stdint.h>
#include <string.h>

typedef struct test_memory {
    uint8_t coordinate_curve[256];
    uint8_t map[256];
    uint8_t interval_table[256];
    uint16_t bases[4];
    uint16_t offsets[4][4];
    uint8_t counts[4];
    uint8_t reads;
    uint16_t fail_base;
} test_memory;

static uint8_t read_test_cells(void *context, uint16_t base_address,
    const uint16_t *offsets, uint8_t count, uint8_t *values)
{
    test_memory *memory = (test_memory *)context;
    uint8_t read_index = memory->reads;
    unsigned int i;

    assert(read_index < 4U);
    memory->bases[read_index] = base_address;
    memory->counts[read_index] = count;
    for (i = 0U; i < count; ++i) {
        memory->offsets[read_index][i] = offsets[i];
    }
    ++memory->reads;
    if (base_address == memory->fail_base) {
        return 0U;
    }

    for (i = 0U; i < count; ++i) {
        if (base_address == 0x7208U) {
            values[i] = memory->coordinate_curve[offsets[i]];
        } else if (base_address == 0x9BC7U) {
            values[i] = memory->map[offsets[i]];
        } else if (base_address == 0x7BC7U) {
            values[i] = memory->interval_table[offsets[i]];
        } else {
            assert(0 && "unexpected code-space base address");
            return 0U;
        }
    }
    return 1U;
}

static uint16_t expected_interval(uint16_t base, uint8_t correction)
{
    uint16_t doubled = base > 0x7FFFU
        ? 0xFFFFU : (uint16_t)(base * 2U);

    return (uint16_t)(((uint32_t)doubled * correction) >> 8);
}

int main(void)
{
    test_memory memory;
    uint8_t expected_correction;
    uint16_t period;
    unsigned int i;

    memset(&memory, 0, sizeof(memory));
    memory.fail_base = 0xFFFFU;
    memory.coordinate_curve[0x52U] = 0x62U;
    for (i = 0U; i < 256U; ++i) {
        memory.map[i] = (uint8_t)(i * 7U + 11U);
    }
    memory.interval_table[0x44U] = 0x34U;
    memory.interval_table[0x45U] = 0x12U;

    assert(openj7_table16_sample_packed(memory.map, 0x57U, 0x62U,
        &expected_correction) == OPENJ7_CALIBRATION_OK);
    period = 0xBEEFU;
    assert(event_period_calculate(0x57U, 0x52U, 0x45U,
        read_test_cells, &memory, &period) == OPENJ7_CALIBRATION_OK);
    assert(period == expected_interval(0x1234U, expected_correction));
    assert(memory.reads == 3U);
    assert(memory.bases[0] == 0x7208U && memory.counts[0] == 1U);
    assert(memory.offsets[0][0] == 0x52U);
    assert(memory.bases[1] == 0x9BC7U && memory.counts[1] == 4U);
    assert(memory.offsets[1][0] == 101U);
    assert(memory.offsets[1][1] == 102U);
    assert(memory.offsets[1][2] == 117U);
    assert(memory.offsets[1][3] == 118U);
    assert(memory.bases[2] == 0x7BC7U && memory.counts[2] == 2U);
    assert(memory.offsets[2][0] == 0x44U);
    assert(memory.offsets[2][1] == 0x45U);

    memory.reads = 0U;
    memory.fail_base = 0x7208U;
    period = 0xBEEFU;
    assert(event_period_calculate(0x57U, 0x52U, 0x45U,
        read_test_cells, &memory, &period) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(period == 0xBEEFU && memory.reads == 1U);

    memory.reads = 0U;
    memory.fail_base = 0x9BC7U;
    period = 0xBEEFU;
    assert(event_period_calculate(0x57U, 0x52U, 0x45U,
        read_test_cells, &memory, &period) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(period == 0xBEEFU && memory.reads == 2U);

    memory.reads = 0U;
    memory.fail_base = 0x7BC7U;
    period = 0xBEEFU;
    assert(event_period_calculate(0x57U, 0x52U, 0x45U,
        read_test_cells, &memory, &period) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(period == 0xBEEFU && memory.reads == 3U);

    assert(event_period_calculate(0U, 0U, 0U, 0, &memory,
        &period) == OPENJ7_CALIBRATION_INVALID_ARGUMENT);
    assert(event_period_calculate(0U, 0U, 0U, read_test_cells,
        &memory, 0) == OPENJ7_CALIBRATION_INVALID_ARGUMENT);
    return 0;
}
