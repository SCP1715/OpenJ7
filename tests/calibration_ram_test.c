#include "openj7/calibration_ram.h"
#include "openj7/calibration_ram_grid.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct test_critical_state {
    uint8_t depth;
    uint16_t enters;
    uint16_t leaves;
} test_critical_state;

typedef struct test_flash_source {
    uint8_t bytes[16];
    uint8_t fail_after_copy;
} test_flash_source;

static uint8_t read_test_flash(
    const openj7_calibration_source_read_request *request) OPENJ7_REENTRANT
{
    test_flash_source *flash;

    if (request == NULL || request->context == NULL
        || request->destination == NULL) {
        return 0U;
    }
    flash = (test_flash_source *)request->context;
    if (request->address > sizeof(flash->bytes)
        || request->length > sizeof(flash->bytes) - request->address) {
        return 0U;
    }
    memcpy(request->destination, flash->bytes + request->address,
        request->length);
    return (uint8_t)(flash->fail_after_copy == 0U);
}

static uint8_t enter_critical(void *context) OPENJ7_REENTRANT
{
    test_critical_state *state = (test_critical_state *)context;
    uint8_t previous = state->depth;
    state->depth = (uint8_t)(state->depth + 1U);
    state->enters = (uint16_t)(state->enters + 1U);
    return previous;
}

static void leave_critical(void *context, uint8_t previous)
    OPENJ7_REENTRANT
{
    test_critical_state *state = (test_critical_state *)context;
    state->depth = previous;
    state->leaves = (uint16_t)(state->leaves + 1U);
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

static void require_byte(uint8_t actual, uint8_t expected,
    const char *message)
{
    if (actual != expected) {
        fprintf(stderr, "%s: expected %u, got %u\n", message,
            (unsigned int)expected, (unsigned int)actual);
        exit(EXIT_FAILURE);
    }
}

static void test_atomic_cell_edits(void)
{
    static const uint8_t defaults[8] = {
        0x10U, 0x20U, 0x30U, 0x40U, 0x50U, 0x60U, 0x70U, 0x80U
    };
    static const uint8_t patch[2] = {0xA1U, 0xA2U};
    static const uint8_t updated_defaults[8] = {
        0x10U, 0x20U, 0x30U, 0x40U, 0x50U, 0x60U, 0x70U, 0x80U
    };
    uint8_t pool[8] = {0U};
    uint8_t first_read[2] = {0U};
    uint8_t second_read[1] = {0U};
    uint16_t generation = 0U;
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};
    openj7_calibration_segment segments[2];

    map.id = 0x1201U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    require_status(openj7_calibration_bank_init(&bank, &map, 1U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize RAM calibration bank");
    require_status(openj7_calibration_readv(&bank, map.id, NULL, 0U,
                      &generation),
        OPENJ7_CALIBRATION_INVALID_ARGUMENT, "reject empty read request");
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_OK, "capture map into RAM pool");
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_OK, "capture is idempotent");
    if (bank.ram_used != sizeof(defaults)
        || memcmp(pool, defaults, sizeof(defaults)) != 0) {
        fprintf(stderr, "capture did not copy exactly one map into RAM\n");
        exit(EXIT_FAILURE);
    }

    segments[0].offset = 1U;
    segments[0].length = (uint8_t)sizeof(first_read);
    segments[0].destination = first_read;
    segments[1].offset = 6U;
    segments[1].length = (uint8_t)sizeof(second_read);
    segments[1].destination = second_read;
    require_status(openj7_calibration_readv(&bank, map.id, segments, 2U,
                      &generation),
        OPENJ7_CALIBRATION_OK, "read captured calibration values");
    require_byte(first_read[0], 0x20U, "initial value 1");
    require_byte(first_read[1], 0x30U, "initial value 2");
    require_byte(second_read[0], 0x70U, "initial value 3");
    if (generation != 0U) {
        fprintf(stderr, "captured map generation should start at zero\n");
        exit(EXIT_FAILURE);
    }

    require_status(openj7_calibration_write(&bank, map.id, 1U, patch, 2U,
                      &generation),
        OPENJ7_CALIBRATION_OK, "atomically edit a two-byte cell");
    require_status(openj7_calibration_readv(&bank, map.id, segments, 2U,
                      &generation),
        OPENJ7_CALIBRATION_OK, "read edited values");
    require_byte(first_read[0], 0xA1U, "edited value 1");
    require_byte(first_read[1], 0xA2U, "edited value 2");
    require_byte(second_read[0], 0x70U, "unmodified value remains intact");
    if (generation != 1U || memcmp(defaults, updated_defaults,
            sizeof(defaults)) != 0) {
        fprintf(stderr, "edit generation or non-volatile defaults are wrong\n");
        exit(EXIT_FAILURE);
    }

    require_status(openj7_calibration_write(&bank, map.id, 7U, patch, 2U,
                      &generation),
        OPENJ7_CALIBRATION_OUT_OF_RANGE, "reject write past map end");
    require_status(openj7_calibration_write(&bank, map.id, 0U, patch, 5U,
                      &generation),
        OPENJ7_CALIBRATION_OUT_OF_RANGE, "reject oversized atomic write");
    require_status(openj7_calibration_write(&bank, 0xFFFFU, 0U, patch, 1U,
                      &generation),
        OPENJ7_CALIBRATION_UNKNOWN_ID, "reject unknown map ID");
    if (critical.depth != 0U || critical.enters != critical.leaves) {
        fprintf(stderr, "critical section was not restored\n");
        exit(EXIT_FAILURE);
    }
}

static void test_grid_sampling_uses_active_ram_cells(void)
{
    static const uint16_t x_axis[2] = {0U, 10U};
    static const uint16_t y_axis[2] = {0U, 10U};
    static const uint8_t defaults[4] = {0U, 10U, 20U, 30U};
    static const uint8_t edited_cell = 40U;
    uint8_t pool[sizeof(defaults)] = {0U};
    int32_t result_q16 = -1L;
    uint16_t generation = 0xFFFFU;
    uint16_t enters_before_sample;
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};
    openj7_grid_view grid = {
        2U, 2U, x_axis, y_axis, NULL
    };

    map.id = 0x2D01U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    require_status(openj7_calibration_bank_init(&bank, &map, 1U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize RAM-backed grid map");
    if (openj7_grid_sample_with_reader(&grid, 5U, 5U, OPENJ7_Q16_ONE, 0L,
            NULL, NULL, &result_q16) != OPENJ7_CALIBRATION_INVALID_ARGUMENT) {
        fprintf(stderr, "grid sampler should reject a missing cell reader\n");
        exit(EXIT_FAILURE);
    }
    if (openj7_calibration_ram_grid_sample(&bank, map.id, &grid, 5U, 5U,
            OPENJ7_Q16_ONE, 0L, &result_q16, &generation)
        != OPENJ7_CALIBRATION_READ_FAILED) {
        fprintf(stderr, "uncaptured grid should not be sampled\n");
        exit(EXIT_FAILURE);
    }
    if (result_q16 != -1L || generation != 0xFFFFU) {
        fprintf(stderr, "failed RAM-grid read changed its output values\n");
        exit(EXIT_FAILURE);
    }
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_OK, "capture grid defaults into active RAM");
    enters_before_sample = critical.enters;
    if (openj7_calibration_ram_grid_sample(&bank, map.id, &grid, 5U, 5U,
            OPENJ7_Q16_ONE, 0L, &result_q16, &generation) != OPENJ7_CALIBRATION_OK) {
        fprintf(stderr, "failed to sample captured RAM grid\n");
        exit(EXIT_FAILURE);
    }
    if (result_q16 != 15L * OPENJ7_Q16_ONE || generation != 0U
        || critical.enters != (uint16_t)(enters_before_sample + 1U)) {
        fprintf(stderr, "initial RAM-backed grid value or generation is wrong\n");
        exit(EXIT_FAILURE);
    }

    require_status(openj7_calibration_write(&bank, map.id, 3U,
                      &edited_cell, 1U, &generation),
        OPENJ7_CALIBRATION_OK, "edit active RAM grid cell");
    if (openj7_calibration_ram_grid_sample(&bank, map.id, &grid, 5U, 5U,
            OPENJ7_Q16_ONE, 0L, &result_q16, &generation) != OPENJ7_CALIBRATION_OK) {
        fprintf(stderr, "failed to resample edited RAM grid\n");
        exit(EXIT_FAILURE);
    }
    if (result_q16 != 35L * OPENJ7_Q16_ONE / 2L || generation != 1U
        || defaults[3] != 30U || critical.depth != 0U
        || critical.enters != critical.leaves) {
        fprintf(stderr, "RAM grid edit visibility or read critical section is wrong\n");
        exit(EXIT_FAILURE);
    }
}

static void test_curve_sampling_uses_active_ram_values(void)
{
    static const uint16_t axis[3] = {0U, 10U, 20U};
    static const uint8_t defaults[3] = {10U, 30U, 50U};
    static const uint8_t edited_value = 50U;
    uint8_t pool[sizeof(defaults)] = {0U};
    int32_t result_q16 = 0L;
    uint16_t generation = 0U;
    uint16_t enters_before_sample;
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};

    map.id = 0x1D01U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    require_status(openj7_calibration_bank_init(&bank, &map, 1U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize RAM-backed curve");
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_OK, "capture curve defaults into RAM");
    enters_before_sample = critical.enters;
    if (openj7_calibration_ram_curve_sample(&bank, map.id, axis, 3U, 5U,
            OPENJ7_Q16_ONE, 0L, &result_q16, &generation) != OPENJ7_CALIBRATION_OK
        || result_q16 != 20L * OPENJ7_Q16_ONE || generation != 0U
        || critical.enters != (uint16_t)(enters_before_sample + 1U)) {
        fprintf(stderr, "initial RAM-backed curve sample is wrong\n");
        exit(EXIT_FAILURE);
    }

    require_status(openj7_calibration_write(&bank, map.id, 1U,
                      &edited_value, 1U, &generation),
        OPENJ7_CALIBRATION_OK, "edit active RAM curve point");
    if (openj7_calibration_ram_curve_sample(&bank, map.id, axis, 3U, 5U,
            OPENJ7_Q16_ONE, 0L, &result_q16, &generation) != OPENJ7_CALIBRATION_OK
        || result_q16 != 30L * OPENJ7_Q16_ONE || generation != 1U
        || defaults[1] != 30U || critical.depth != 0U
        || critical.enters != critical.leaves) {
        fprintf(stderr, "RAM curve edit visibility or critical section is wrong\n");
        exit(EXIT_FAILURE);
    }
}

static void test_flash_reader_capture_publishes_only_complete_copy(void)
{
    static const uint8_t expected[4] = { 0x31U, 0x42U, 0x53U, 0x64U };
    uint8_t pool[4] = {0U};
    test_flash_source flash = {
        { 0x10U, 0x20U, 0x30U, 0x31U, 0x42U, 0x53U, 0x64U, 0x70U,
          0x80U, 0x90U, 0xA0U, 0xB0U, 0xC0U, 0xD0U, 0xE0U, 0xF0U },
        1U
    };
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};

    map.id = 0xF001U;
    map.size = (uint16_t)sizeof(expected);
    map.nonvolatile_address = 3U;
    map.read_nonvolatile = read_test_flash;
    map.read_context = &flash;
    require_status(openj7_calibration_bank_init(&bank, &map, 1U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize flash-backed calibration map");
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_SOURCE_READ_FAILED,
        "do not publish an incomplete flash read");
    if (map.captured != 0U || bank.ram_used != 0U) {
        fprintf(stderr, "failed flash read was published as a captured map\n");
        exit(EXIT_FAILURE);
    }

    flash.fail_after_copy = 0U;
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_OK, "retry complete flash-backed capture");
    if (map.captured == 0U || bank.ram_used != sizeof(expected)
        || memcmp(pool, expected, sizeof(expected)) != 0) {
        fprintf(stderr, "flash-backed capture differs from source bytes\n");
        exit(EXIT_FAILURE);
    }
}

static void test_batched_point_edits_commit_once(void)
{
    static const uint8_t defaults[64] = {
        0U, 1U, 2U, 3U, 4U, 5U, 6U, 7U,
        8U, 9U, 10U, 11U, 12U, 13U, 14U, 15U
    };
    static const uint8_t first_patch[2] = {0xA1U, 0xA2U};
    static const uint8_t second_patch[3] = {0xB1U, 0xB2U, 0xB3U};
    static const uint8_t patch4[4] = {0xC1U, 0xC2U, 0xC3U, 0xC4U};
    static const uint8_t patch5[5] = {0xD1U, 0xD2U, 0xD3U, 0xD4U, 0xD5U};
    uint8_t pool[sizeof(defaults)] = {0U};
    uint8_t first_read[2] = {0U};
    uint8_t second_read[3] = {0U};
    uint16_t generation = 0U;
    uint16_t enters_before_write;
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};
    openj7_calibration_write_segment writes[2];
    openj7_calibration_write_segment max_writes[8];
    openj7_calibration_write_segment oversized_writes[8];
    uint8_t i;

    map.id = 0xB001U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    require_status(openj7_calibration_bank_init(&bank, &map, 1U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize batched-write map");
    require_status(openj7_calibration_capture(&bank, map.id),
        OPENJ7_CALIBRATION_OK, "capture batched-write map");

    writes[0].offset = 1U;
    writes[0].length = (uint8_t)sizeof(first_patch);
    writes[0].source = first_patch;
    writes[1].offset = 8U;
    writes[1].length = (uint8_t)sizeof(second_patch);
    writes[1].source = second_patch;
    enters_before_write = critical.enters;
    require_status(openj7_calibration_writev(&bank, map.id, writes, 2U,
                      &generation),
        OPENJ7_CALIBRATION_OK, "commit two map regions atomically");
    if (critical.enters != (uint16_t)(enters_before_write + 1U)
        || critical.depth != 0U || generation != 1U) {
        fprintf(stderr, "batched edit did not use one critical section/revision\n");
        exit(EXIT_FAILURE);
    }

    {
        openj7_calibration_segment reads[2];
        reads[0].offset = writes[0].offset;
        reads[0].length = writes[0].length;
        reads[0].destination = first_read;
        reads[1].offset = writes[1].offset;
        reads[1].length = writes[1].length;
        reads[1].destination = second_read;
        require_status(openj7_calibration_readv(&bank, map.id, reads, 2U,
                          &generation),
            OPENJ7_CALIBRATION_OK, "read batched edit");
    }
    if (memcmp(first_read, first_patch, sizeof(first_patch)) != 0
        || memcmp(second_read, second_patch, sizeof(second_patch)) != 0
        || generation != 1U) {
        fprintf(stderr, "batched map edit values/revision are wrong\n");
        exit(EXIT_FAILURE);
    }

    writes[1].offset = 2U;
    enters_before_write = critical.enters;
    require_status(openj7_calibration_writev(&bank, map.id, writes, 2U,
                      &generation),
        OPENJ7_CALIBRATION_INVALID_LAYOUT, "reject overlapping batch ranges");
    if (critical.enters != enters_before_write || generation != 1U
        || pool[2] != first_patch[1]) {
        fprintf(stderr, "rejected batch modified map state\n");
        exit(EXIT_FAILURE);
    }

    for (i = 0U; i < 8U; ++i) {
        max_writes[i].offset = (uint16_t)i * 4U;
        max_writes[i].length = (uint8_t)sizeof(patch4);
        max_writes[i].source = patch4;
        oversized_writes[i].offset = (uint16_t)i * 4U;
        oversized_writes[i].length = (uint8_t)sizeof(patch4);
        oversized_writes[i].source = patch4;
    }
    oversized_writes[7].length = (uint8_t)sizeof(patch5);
    oversized_writes[7].source = patch5;
    enters_before_write = critical.enters;
    require_status(openj7_calibration_writev(&bank, map.id, max_writes, 8U,
                      &generation),
        OPENJ7_CALIBRATION_OK, "accept maximum 32-byte batch");
    if (critical.enters != (uint16_t)(enters_before_write + 1U)
        || generation != 2U) {
        fprintf(stderr, "maximum-sized batch did not commit once\n");
        exit(EXIT_FAILURE);
    }
    enters_before_write = critical.enters;
    require_status(openj7_calibration_writev(&bank, map.id,
                      oversized_writes, 8U, &generation),
        OPENJ7_CALIBRATION_OUT_OF_RANGE, "reject batch over 32 bytes");
    if (critical.enters != enters_before_write || generation != 2U) {
        fprintf(stderr, "oversized batch changed active map state\n");
        exit(EXIT_FAILURE);
    }
    if (critical.enters != critical.leaves) {
        fprintf(stderr, "batched write left interrupts masked\n");
        exit(EXIT_FAILURE);
    }
}

static void test_one_32_by_32_map_fits(void)
{
    uint8_t defaults[1024];
    uint8_t pool[OPENJ7_CALIBRATION_RAM_BUDGET];
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map maps[2] = {{0}};
    openj7_calibration_bank bank = {0};
    uint16_t i;

    for (i = 0U; i < (uint16_t)sizeof(defaults); ++i) {
        defaults[i] = 0x5AU;
    }

    maps[0].id = 0x3201U;
    maps[0].size = (uint16_t)sizeof(defaults);
    maps[0].nonvolatile_defaults = defaults;
    maps[1].id = 0x3202U;
    maps[1].size = 1U;
    maps[1].nonvolatile_defaults = defaults;

    require_status(openj7_calibration_bank_init(&bank, maps, 2U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize 32x32 pool test");
    require_status(openj7_calibration_capture(&bank, maps[0].id),
        OPENJ7_CALIBRATION_OK, "capture 32x32 map");
    require_status(openj7_calibration_capture(&bank, maps[1].id),
        OPENJ7_CALIBRATION_NO_MEMORY, "reject map after 32x32 fills pool");
    if (bank.ram_used != OPENJ7_CALIBRATION_RAM_BUDGET
        || pool[0] != 0x5AU || pool[1023] != 0x5AU) {
        fprintf(stderr, "32x32 capture did not consume exactly the RAM budget\n");
        exit(EXIT_FAILURE);
    }
}

static void test_four_16_by_16_maps_fit(void)
{
    uint8_t defaults[5][256];
    uint8_t pool[OPENJ7_CALIBRATION_RAM_BUDGET];
    test_critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map maps[5] = {{0}};
    openj7_calibration_bank bank = {0};
    uint8_t i;
    uint16_t j;

    for (i = 0U; i < 5U; ++i) {
        for (j = 0U; j < 256U; ++j) {
            defaults[i][j] = (uint8_t)(0x60U + i);
        }
    }

    for (i = 0U; i < 5U; ++i) {
        maps[i].id = (uint16_t)(0x1600U + i);
        maps[i].size = (uint16_t)sizeof(defaults[i]);
        maps[i].nonvolatile_defaults = defaults[i];
    }
    require_status(openj7_calibration_bank_init(&bank, maps, 5U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize 16x16 pool test");
    for (i = 0U; i < 4U; ++i) {
        require_status(openj7_calibration_capture(&bank, maps[i].id),
            OPENJ7_CALIBRATION_OK, "capture one 16x16 map");
    }
    require_status(openj7_calibration_capture(&bank, maps[4].id),
        OPENJ7_CALIBRATION_NO_MEMORY, "reject fifth 16x16 map");
    if (bank.ram_used != OPENJ7_CALIBRATION_RAM_BUDGET) {
        fprintf(stderr, "four 16x16 maps should consume the full RAM budget\n");
        exit(EXIT_FAILURE);
    }
    for (i = 0U; i < 4U; ++i) {
        require_byte(pool[(uint16_t)i * 256U], (uint8_t)(0x60U + i),
            "captured map pool offset");
        require_byte(pool[(uint16_t)i * 256U + 255U],
            (uint8_t)(0x60U + i), "captured map pool end");
    }
}

static void test_capture_many_preflights_and_rolls_back(void)
{
    static const uint8_t defaults_a[4] = {0x10U, 0x11U, 0x12U, 0x13U};
    static const uint8_t defaults_b[4] = {0x20U, 0x21U, 0x22U, 0x23U};
    static const uint16_t two_maps[] = {0xA001U, 0xA002U};
    static const uint16_t duplicate_maps[] = {0xA001U, 0xA001U};
    static const uint16_t unknown_map[] = {0xA004U};
    static const uint16_t failing_maps[] = {0xA001U, 0xA003U};
    static const uint16_t all_maps[] = {0xA001U, 0xA002U, 0xA003U};
    uint8_t pool[12] = {0U};
    test_critical_state critical = {0U, 0U, 0U};
    test_flash_source flash = {{0x30U, 0x31U, 0x32U, 0x33U}, 1U};
    openj7_calibration_map maps[3] = {{0}};
    openj7_calibration_bank bank = {0};

    maps[0].id = 0xA001U;
    maps[0].size = (uint16_t)sizeof(defaults_a);
    maps[0].nonvolatile_defaults = defaults_a;
    maps[1].id = 0xA002U;
    maps[1].size = (uint16_t)sizeof(defaults_b);
    maps[1].nonvolatile_defaults = defaults_b;
    maps[2].id = 0xA003U;
    maps[2].size = 4U;
    maps[2].read_nonvolatile = read_test_flash;
    maps[2].read_context = &flash;
    require_status(openj7_calibration_bank_init(&bank, maps, 3U, pool,
                      (uint16_t)sizeof(pool), enter_critical, leave_critical,
                      &critical),
        OPENJ7_CALIBRATION_OK, "initialize multi-map capture test");

    bank.ram_capacity = 7U;
    require_status(openj7_calibration_capture_many(&bank, two_maps, 2U),
        OPENJ7_CALIBRATION_NO_MEMORY,
        "preflight insufficient multi-map capacity");
    if (bank.ram_used != 0U || maps[0].captured != 0U
        || maps[1].captured != 0U) {
        fputs("capacity preflight partially captured maps\n", stderr);
        exit(EXIT_FAILURE);
    }
    bank.ram_capacity = (uint16_t)sizeof(pool);
    require_status(openj7_calibration_capture_many(&bank, unknown_map, 1U),
        OPENJ7_CALIBRATION_UNKNOWN_ID, "reject unknown map in capture set");
    require_status(openj7_calibration_capture_many(&bank, duplicate_maps, 2U),
        OPENJ7_CALIBRATION_INVALID_LAYOUT,
        "reject duplicate map in capture set");
    require_status(openj7_calibration_capture_many(&bank, failing_maps, 2U),
        OPENJ7_CALIBRATION_SOURCE_READ_FAILED,
        "rollback capture set after source read failure");
    if (bank.ram_used != 0U || maps[0].captured != 0U
        || maps[2].captured != 0U || critical.depth != 0U) {
        fputs("failed multi-map capture was not rolled back\n", stderr);
        exit(EXIT_FAILURE);
    }

    flash.fail_after_copy = 0U;
    require_status(openj7_calibration_capture_many(&bank, all_maps, 3U),
        OPENJ7_CALIBRATION_OK, "capture complete multi-map set");
    if (bank.ram_used != sizeof(pool) || maps[0].ram_offset != 0U
        || maps[1].ram_offset != 4U || maps[2].ram_offset != 8U) {
        fputs("multi-map capture offsets/budget are incorrect\n", stderr);
        exit(EXIT_FAILURE);
    }
    require_byte(pool[0], 0x10U, "first map after multi-map capture");
    require_byte(pool[4], 0x20U, "second map after multi-map capture");
    require_byte(pool[8], 0x30U, "third map after multi-map capture");
}

int main(void)
{
    test_atomic_cell_edits();
    test_grid_sampling_uses_active_ram_cells();
    test_curve_sampling_uses_active_ram_values();
    test_flash_reader_capture_publishes_only_complete_copy();
    test_batched_point_edits_commit_once();
    test_one_32_by_32_map_fits();
    test_four_16_by_16_maps_fit();
    test_capture_many_preflights_and_rolls_back();
    return EXIT_SUCCESS;
}
