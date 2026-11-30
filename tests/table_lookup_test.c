#include "openj7/table_lookup.h"
#include "openj7/calibration_ram_grid.h"

#include <assert.h>
#include <string.h>

typedef struct critical_state {
    uint8_t depth;
    uint16_t enters;
    uint16_t leaves;
} critical_state;

static uint8_t enter_critical(void *context) OPENJ7_REENTRANT
{
    critical_state *state = (critical_state *)context;
    uint8_t previous = state->depth;
    state->depth = (uint8_t)(state->depth + 1U);
    state->enters = (uint16_t)(state->enters + 1U);
    return previous;
}

static void leave_critical(void *context, uint8_t previous)
    OPENJ7_REENTRANT
{
    critical_state *state = (critical_state *)context;
    state->depth = previous;
    state->leaves = (uint16_t)(state->leaves + 1U);
}

static void target_lookup_uses_packed_coordinates_and_q8_truncation(void)
{
    uint8_t cells[OPENJ7_MAP16_CELL_COUNT];
    uint8_t result = 0xA5U;
    uint16_t i;

    for (i = 0U; i < OPENJ7_MAP16_CELL_COUNT; ++i) {
        cells[i] = (uint8_t)i;
    }
    assert(openj7_table16_sample_packed(cells, 0x23U, 0x45U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 71U);

    memset(cells, 0, sizeof(cells));
    cells[0] = 0U;
    cells[1] = 32U;
    cells[16] = 16U;
    cells[17] = 64U;
    assert(openj7_table16_sample_packed(cells, 0x08U, 0x08U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 28U);

    memset(cells, 0xFF, sizeof(cells));
    assert(openj7_table16_sample_packed(cells, 0x78U, 0x98U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 0xFFU);
}

static void exact_nodes_and_boundary_coordinates_are_safe(void)
{
    uint8_t cells[OPENJ7_MAP16_CELL_COUNT];
    uint8_t result = 0U;

    memset(cells, 0, sizeof(cells));
    cells[15U * 16U + 15U] = 0xE7U;
    assert(openj7_table16_sample_packed(cells, 0xF0U, 0xF0U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 0xE7U);

    cells[14U * 16U + 15U] = 100U;
    cells[15U * 16U + 15U] = 200U;
    assert(openj7_table16_sample_packed(cells, 0xF0U, 0xE8U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 150U);
    assert(openj7_table16_sample_packed(cells, 0xF1U, 0x00U, &result)
        == OPENJ7_CALIBRATION_INVALID_AXIS);
    assert(openj7_table16_sample_packed(cells, 0x00U, 0xF1U, &result)
        == OPENJ7_CALIBRATION_INVALID_AXIS);
}

static void specialized_32_wide_lookups_decode_target_coordinate_bits(void)
{
    uint8_t map32[OPENJ7_MAP32_CELL_COUNT];
    uint8_t map32x16[OPENJ7_MAP32X16_CELL_COUNT];
    uint8_t result = 0U;
    uint8_t x;
    uint8_t y;

    for (y = 0U; y < 32U; ++y) {
        for (x = 0U; x < 32U; ++x) {
            map32[(uint16_t)y * 32U + x] =
                (uint8_t)(2U * x + 3U * y);
            if (y < 16U) {
                map32x16[(uint16_t)y * 32U + x] =
                    (uint8_t)(2U * x + 3U * y);
            }
        }
    }
    assert(openj7_table32_sample_packed(map32, 0x13U, 0x25U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 18U);
    assert(openj7_table32x16_sample_packed(map32x16, 0x13U, 0x45U,
        &result) == OPENJ7_CALIBRATION_OK);
    assert(result == 17U);

    assert(openj7_table32_sample_packed(map32, 0xFCU, 0x00U, &result)
        == OPENJ7_CALIBRATION_INVALID_AXIS);
    assert(openj7_table32x16_sample_packed(map32x16, 0x00U, 0xF1U,
        &result) == OPENJ7_CALIBRATION_INVALID_AXIS);
}

static void byte_pair_interpolation_preserves_target_rounding_branches(void)
{
    uint16_t lower;
    uint16_t upper;
    uint16_t fraction;

    assert(openj7_interpolate_byte_pair(0U, 1U, 127U) == 0U);
    assert(openj7_interpolate_byte_pair(0U, 1U, 128U) == 1U);
    assert(openj7_interpolate_byte_pair(0U, 255U, 128U) == 128U);
    assert(openj7_interpolate_byte_pair(255U, 0U, 128U) == 128U);
    assert(openj7_interpolate_byte_pair(1U, 0U, 255U) == 1U);
    assert(openj7_interpolate_byte_pair(200U, 100U, 255U) == 101U);
    assert(openj7_interpolate_byte_pair_floor(100U, 200U, 96U) == 137U);
    assert(openj7_interpolate_byte_pair_floor(200U, 100U, 96U) == 162U);

    for (lower = 0U; lower <= 0xFFU; ++lower) {
        for (upper = 0U; upper <= 0xFFU; ++upper) {
            for (fraction = 0U; fraction <= 0xFFU; ++fraction) {
                uint32_t delta = lower <= upper
                    ? (uint32_t)(upper - lower)
                    : (uint32_t)(lower - upper);
                uint32_t product = delta * fraction;
                uint8_t expected_target = lower <= upper
                    ? (uint8_t)(lower + ((product + 0x80U) >> 8))
                    : (uint8_t)(lower - (product >> 8));
                uint8_t expected_floor = (uint8_t)(
                    ((uint32_t)lower * (256U - fraction)
                        + (uint32_t)upper * fraction) >> 8);

                assert(openj7_interpolate_byte_pair((uint8_t)lower,
                    (uint8_t)upper, (uint8_t)fraction)
                    == expected_target);
                assert(openj7_interpolate_byte_pair_floor((uint8_t)lower,
                    (uint8_t)upper, (uint8_t)fraction)
                    == expected_floor);
            }
        }
    }
}

static void packed_curve_uses_target_fraction_encoding_and_bounds(void)
{
    uint8_t curve[32] = {0U};
    uint8_t result = 0xA5U;

    curve[4] = 100U;
    curve[5] = 200U;
    assert(openj7_curve32_sample_packed(curve, 0x23U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 137U);
    curve[31] = 0xD3U;
    assert(openj7_curve32_sample_packed(curve, 0xF8U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 0xD3U);
    assert(openj7_curve32_sample_packed(curve, 0xFFU, &result)
        == OPENJ7_CALIBRATION_INVALID_AXIS);
}

static void step5_curve_reproduces_divide_cap_and_fraction_conversion(void)
{
    uint8_t curve[38] = {0U};
    uint8_t result = 0xA5U;
    uint16_t input;
    uint8_t i;

    for (i = 0U; i < sizeof(curve); ++i) {
        curve[i] = (uint8_t)((uint16_t)i * 73U + 29U);
    }

    curve[0] = 0U;
    curve[1] = 100U;
    curve[36] = 100U;
    curve[37] = 0U;
    assert(openj7_curve_step5_sample(curve, sizeof(curve), 4U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 80U);
    assert(openj7_curve_step5_sample(curve, sizeof(curve), 5U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 100U);
    assert(openj7_curve_step5_sample(curve, sizeof(curve), 254U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 21U);
    assert(openj7_curve_step5_sample(curve, sizeof(curve), 255U, &result)
        == OPENJ7_CALIBRATION_OK);
    assert(result == 100U);
    assert(openj7_curve_step5_sample(curve, 37U, 4U, &result)
        == OPENJ7_CALIBRATION_INVALID_ARGUMENT);

    for (input = 0U; input <= 0xFFU; ++input) {
        uint8_t index = (uint8_t)(input / 5U);
        uint8_t remainder = (uint8_t)(input % 5U);
        uint8_t fraction = (uint8_t)(remainder * 51U);
        uint8_t lower;
        uint8_t upper;
        uint8_t expected;

        if (index > 36U) {
            index = 36U;
        }
        lower = curve[index];
        upper = curve[index + (fraction != 0U ? 1U : 0U)];
        if (upper >= lower) {
            uint16_t product = (uint16_t)(upper - lower) * fraction;
            expected = (uint8_t)(lower
                + (uint8_t)((product + 0x80U) >> 8));
        }
        else {
            uint16_t product = (uint16_t)(lower - upper) * fraction;
            expected = (uint8_t)(lower - (uint8_t)(product >> 8));
        }
        assert(openj7_curve_step5_sample(curve, sizeof(curve),
            (uint8_t)input, &result) == OPENJ7_CALIBRATION_OK);
        assert(result == expected);
    }
}

static void active_ram_table_edits_are_visible_to_target_lookup(void)
{
    static const uint8_t defaults[OPENJ7_MAP16_CELL_COUNT] = {0U};
    uint8_t pool[OPENJ7_MAP16_CELL_COUNT] = {0U};
    uint8_t result = 0xA5U;
    uint8_t edited = 255U;
    uint16_t generation = 0xFFFFU;
    critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};

    map.id = 0x1601U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    assert(openj7_calibration_bank_init(&bank, &map, 1U, pool,
        (uint16_t)sizeof(pool), enter_critical, leave_critical, &critical)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_map16_sample(&bank, map.id, 0x88U, 0x88U,
        &result, &generation) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(result == 0xA5U && generation == 0xFFFFU);

    assert(openj7_calibration_capture(&bank, map.id) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_map16_sample(&bank, map.id, 0x88U, 0x88U,
        &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 0U && generation == 0U);
    assert(openj7_calibration_write(&bank, map.id, 8U * 16U + 8U,
        &edited, 1U, &generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_map16_sample(&bank, map.id, 0x88U, 0x88U,
        &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 63U && generation == 1U);
    assert(defaults[8U * 16U + 8U] == 0U);
    assert(critical.depth == 0U && critical.enters == critical.leaves);
}

static void wide_ram_tables_use_their_declared_stride_and_size(void)
{
    static const uint8_t defaults32[OPENJ7_MAP32_CELL_COUNT] = {0U};
    static const uint8_t defaults32x16[OPENJ7_MAP32X16_CELL_COUNT] = {0U};
    uint8_t pool32[sizeof(defaults32)] = {0U};
    uint8_t pool32x16[sizeof(defaults32x16)] = {0U};
    uint8_t result = 0xA5U;
    uint8_t edited = 255U;
    uint16_t generation = 0U;
    critical_state critical32 = {0U, 0U, 0U};
    critical_state critical32x16 = {0U, 0U, 0U};
    openj7_calibration_map map32 = {0};
    openj7_calibration_map map32x16 = {0};
    openj7_calibration_bank bank32 = {0};
    openj7_calibration_bank bank32x16 = {0};

    map32.id = 0x3201U;
    map32.size = (uint16_t)sizeof(defaults32);
    map32.nonvolatile_defaults = defaults32;
    assert(openj7_calibration_bank_init(&bank32, &map32, 1U, pool32,
        (uint16_t)sizeof(pool32), enter_critical, leave_critical, &critical32)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank32, map32.id)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_write(&bank32, map32.id, 16U * 32U + 16U,
        &edited, 1U, &generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_map32_sample(&bank32, map32.id, 0x7CU,
        0x7CU, &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 63U && generation == 1U);

    result = 0xA5U;
    generation = 0U;
    map32x16.id = 0x3216U;
    map32x16.size = (uint16_t)sizeof(defaults32x16);
    map32x16.nonvolatile_defaults = defaults32x16;
    assert(openj7_calibration_bank_init(&bank32x16, &map32x16, 1U,
        pool32x16, (uint16_t)sizeof(pool32x16), enter_critical,
        leave_critical, &critical32x16) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank32x16, map32x16.id)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_write(&bank32x16, map32x16.id,
        8U * 32U + 16U, &edited, 1U, &generation)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_map32x16_sample(&bank32x16, map32x16.id,
        0x7CU, 0x78U, &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 63U && generation == 1U);
    assert(critical32.depth == 0U && critical32.enters == critical32.leaves
        && critical32x16.depth == 0U
        && critical32x16.enters == critical32x16.leaves);
}

static void byte_curve_reads_are_atomic_and_use_active_ram(void)
{
    static const uint8_t defaults[3] = {200U, 100U, 50U};
    uint8_t pool[sizeof(defaults)] = {0U};
    uint8_t result = 0xA5U;
    uint8_t edited = 0U;
    uint16_t generation = 0xFFFFU;
    critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};

    map.id = 0x1D02U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    assert(openj7_calibration_bank_init(&bank, &map, 1U, pool,
        (uint16_t)sizeof(pool), enter_critical, leave_critical, &critical)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_byte_curve_sample(&bank, map.id, 0U,
        255U, &result, &generation) == OPENJ7_CALIBRATION_NOT_CAPTURED);
    assert(result == 0xA5U && generation == 0xFFFFU);
    assert(openj7_calibration_capture(&bank, map.id) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_byte_curve_sample(&bank, map.id, 0U,
        255U, &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 101U && generation == 0U);
    assert(openj7_calibration_write(&bank, map.id, 1U, &edited, 1U,
        &generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_byte_curve_sample(&bank, map.id, 0U,
        255U, &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 1U && generation == 1U);
    assert(openj7_calibration_ram_byte_curve_sample(&bank, map.id, 2U,
        0U, &result, &generation) == OPENJ7_CALIBRATION_OUT_OF_RANGE);
    assert(result == 1U && generation == 1U);
    assert(defaults[1] == 100U && critical.depth == 0U
        && critical.enters == critical.leaves);
}

static void packed_curve_reads_active_ram_values(void)
{
    static const uint8_t defaults[32] = {0U};
    uint8_t pool[sizeof(defaults)] = {0U};
    uint8_t result = 0xA5U;
    uint8_t edited = 200U;
    uint16_t generation = 0xFFFFU;
    critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};

    map.id = 0x1D03U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    assert(openj7_calibration_bank_init(&bank, &map, 1U, pool,
        (uint16_t)sizeof(pool), enter_critical, leave_critical, &critical)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, map.id) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_write(&bank, map.id, 5U, &edited, 1U,
        &generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_curve32_packed_sample(&bank, map.id,
        0x23U, &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 75U && generation == 1U);
    assert(defaults[5] == 0U && critical.depth == 0U
        && critical.enters == critical.leaves);
}

static void step5_curve_reads_active_ram_values(void)
{
    static const uint8_t defaults[38] = {0U};
    uint8_t pool[sizeof(defaults)] = {0U};
    uint8_t result = 0xA5U;
    uint8_t edited = 100U;
    uint16_t generation = 0xFFFFU;
    critical_state critical = {0U, 0U, 0U};
    openj7_calibration_map map = {0};
    openj7_calibration_bank bank = {0};

    map.id = 0x1D04U;
    map.size = (uint16_t)sizeof(defaults);
    map.nonvolatile_defaults = defaults;
    assert(openj7_calibration_bank_init(&bank, &map, 1U, pool,
        (uint16_t)sizeof(pool), enter_critical, leave_critical, &critical)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, map.id) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_write(&bank, map.id, 1U, &edited, 1U,
        &generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_curve_step5_sample(&bank, map.id,
        sizeof(defaults), 4U, &result, &generation) == OPENJ7_CALIBRATION_OK);
    assert(result == 80U && generation == 1U);
    assert(defaults[1] == 0U && critical.depth == 0U
        && critical.enters == critical.leaves);
}

int main(void)
{
    target_lookup_uses_packed_coordinates_and_q8_truncation();
    exact_nodes_and_boundary_coordinates_are_safe();
    specialized_32_wide_lookups_decode_target_coordinate_bits();
    byte_pair_interpolation_preserves_target_rounding_branches();
    packed_curve_uses_target_fraction_encoding_and_bounds();
    step5_curve_reproduces_divide_cap_and_fraction_conversion();
    active_ram_table_edits_are_visible_to_target_lookup();
    wide_ram_tables_use_their_declared_stride_and_size();
    byte_curve_reads_are_atomic_and_use_active_ram();
    packed_curve_reads_active_ram_values();
    step5_curve_reads_active_ram_values();
    return 0;
}
