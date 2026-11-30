#include "openj7/cycle_fill.h"
#include "openj7/byte_interpolation.h"
#include "openj7/calibration_ram_grid.h"

#include <assert.h>
#include <string.h>

typedef struct map_reader {
    const uint8_t *cells;
    uint8_t fail;
    uint8_t reads;
    uint16_t last_offsets[4];
} map_reader;

typedef struct curve_reader {
    uint8_t lower_value;
    uint8_t upper_value;
    uint8_t fail;
    uint16_t offsets[2];
} curve_reader;

typedef struct cycle_fill_code_reader {
    uint8_t curve[33];
    uint8_t load_map[256];
    uint16_t fail_address;
    uint8_t fail;
    uint16_t reads[3];
    uint8_t read_count;
} cycle_fill_code_reader;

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

static uint8_t read_cells(void *context, const uint16_t offsets[4],
    uint8_t values[4])
{
    map_reader *reader = (map_reader *)context;
    uint8_t i;

    reader->reads = (uint8_t)(reader->reads + 1U);
    if (reader->fail != 0U) {
        return 0U;
    }
    for (i = 0U; i < 4U; ++i) {
        reader->last_offsets[i] = offsets[i];
        values[i] = reader->cells[offsets[i]];
    }
    return 1U;
}

static uint8_t read_curve_cells(void *context, const uint16_t offsets[2],
    uint8_t values[2])
{
    curve_reader *reader = (curve_reader *)context;

    reader->offsets[0] = offsets[0];
    reader->offsets[1] = offsets[1];
    if (reader->fail != 0U) {
        return 0U;
    }
    values[0] = reader->lower_value;
    values[1] = reader->upper_value;
    return 1U;
}

static uint8_t read_cycle_fill_code(cycle_fill_code_reader *reader,
    const openj7_cycle_fill_lookup *lookup,
    openj7_cycle_fill_samples *values)
{
    uint16_t addresses[3];
    uint8_t *destinations[3];
    uint8_t i;

    if (reader == 0 || lookup == 0 || values == 0
        || reader->read_count != 0U) {
        return 0U;
    }
    addresses[0] = (uint16_t)(0x6104U + lookup->curve_position);
    addresses[1] = (uint16_t)(0x6105U + lookup->curve_position);
    addresses[2] = (uint16_t)(0x7208U + lookup->load_index);
    destinations[0] = &values->curve_lower;
    destinations[1] = &values->curve_upper;
    destinations[2] = &values->packed_load_coordinate;
    for (i = 0U; i < 3U; ++i) {
        uint16_t address = addresses[i];

        reader->reads[i] = address;
        reader->read_count = (uint8_t)(reader->read_count + 1U);
        if (reader->fail != 0U && address == reader->fail_address) {
            return 0U;
        }
        if (address >= 0x6104U && address <= 0x6124U) {
            *destinations[i] = reader->curve[address - 0x6104U];
        } else if (address >= 0x7208U && address <= 0x7307U) {
            *destinations[i] = reader->load_map[address - 0x7208U];
        } else {
            return 0U;
        }
    }
    return 1U;
}

static void cycle_fill_sensor_coordinates_follow_observed_producers(void)
{
    cycle_fill_code_reader reader = {{0U}, {0U}, 0U, 0U, {0U}, 0U};
    openj7_cycle_fill_coordinates coordinates = {0xA5U, 0xA5U, 0xA5U,
        0xA5U};
    openj7_cycle_fill_lookup lookup = {0U, 0U, 0U};
    openj7_cycle_fill_samples code_values = {0U, 0U, 0U};
    openj7_cycle_fill_inputs sensor_input = {0U, 0U, 0x34U,
        0xC0U, 0x48U};
    for (unsigned int i = 0U; i < 33U; ++i) {
        reader.curve[i] = (uint8_t)(0x10U + i * 3U);
    }
    for (unsigned int i = 0U; i < 256U; ++i) {
        reader.load_map[i] = (uint8_t)(255U - i);
    }

    for (unsigned int raw_curve_input = 0U;
         raw_curve_input <= 0xFFU; ++raw_curve_input) {
        for (unsigned int raw_load_input = 0U;
             raw_load_input <= 0xFFU; ++raw_load_input) {
            uint8_t raw_curve = (uint8_t)raw_curve_input;
            uint8_t raw_load = (uint8_t)raw_load_input;
            uint8_t position = (uint8_t)(raw_curve >> 3U);
            uint8_t fraction = (uint8_t)(raw_curve << 5U);
            uint8_t mapped;
            uint8_t fill;
            uint8_t expected_curve_index;
            uint8_t expected_curve_fraction;
            uint8_t expected_load_index;
            uint16_t scaled;
            uint8_t expected_packed_load_coordinate;

            if (raw_load < 0x34U) {
                expected_load_index = 0U;
            } else {
                scaled = (uint16_t)0xC0U * (uint16_t)(raw_load - 0x34U);
                expected_load_index = (uint8_t)(scaled >> 8U);
                if (expected_load_index > 0x48U) {
                    expected_load_index = 0x48U;
                }
            }
            expected_packed_load_coordinate = reader.load_map[expected_load_index];
            reader.read_count = 0U;
            sensor_input.raw_curve_input = raw_curve;
            sensor_input.raw_load_input = raw_load;
            assert(openj7_cycle_fill_coordinates_from_inputs(&sensor_input,
                &lookup)
                == OPENJ7_CALIBRATION_OK);
            assert(lookup.curve_position == position);
            assert(lookup.curve_fraction == fraction);
            assert(lookup.load_index == expected_load_index);
            assert(read_cycle_fill_code(&reader, &lookup, &code_values));
            mapped = openj7_interpolate_byte_pair(code_values.curve_lower,
                code_values.curve_upper, lookup.curve_fraction);
            fill = mapped >= 0x14U ? (uint8_t)(mapped - 0x14U) : 0U;
            expected_curve_index = (uint8_t)(fill / 5U);
            expected_curve_fraction = (uint8_t)(fill % 5U * 0x33U);
            if (expected_curve_index > 0x24U) {
                expected_curve_index = 0x24U;
            }
            assert(openj7_cycle_fill_coordinates_from_samples(&lookup,
                &code_values, &coordinates) == OPENJ7_CALIBRATION_OK);
            assert(coordinates.curve_index == expected_curve_index);
            assert(coordinates.curve_fraction == expected_curve_fraction);
            assert(coordinates.load_index == expected_load_index);
            assert(coordinates.packed_load_coordinate == expected_packed_load_coordinate);
            assert(reader.read_count == 3U);
            assert(reader.reads[0] == (uint16_t)(0x6104U + position));
            assert(reader.reads[1] == (uint16_t)(0x6105U + position));
            assert(reader.reads[2]
                == (uint16_t)(0x7208U + expected_load_index));
        }
    }

    sensor_input.load_origin = 0U;
    sensor_input.load_limit = 0xFFU;
    for (unsigned int scale = 0U; scale <= 0xFFU; ++scale) {
        sensor_input.load_scale = (uint8_t)scale;
        for (unsigned int raw_load = 0U; raw_load <= 0xFFU; ++raw_load) {
            uint16_t expected_product = (uint16_t)(scale * raw_load);

            sensor_input.raw_load_input = (uint8_t)raw_load;
            assert(openj7_cycle_fill_coordinates_from_inputs(&sensor_input,
                &lookup) == OPENJ7_CALIBRATION_OK);
            assert(lookup.load_index == (uint8_t)(expected_product >> 8U));
        }
    }

    reader.fail = 1U;
    reader.fail_address = 0x7208U + 0x39U;
    reader.read_count = 0U;
    coordinates.curve_index = 0xA5U;
    coordinates.curve_fraction = 0xA5U;
    coordinates.load_index = 0xA5U;
    coordinates.packed_load_coordinate = 0xA5U;
    sensor_input.load_origin = 0x34U;
    sensor_input.load_scale = 0xC0U;
    sensor_input.load_limit = 0x48U;
    sensor_input.raw_curve_input = 0x38U;
    sensor_input.raw_load_input = 0x80U;
    assert(openj7_cycle_fill_coordinates_from_inputs(&sensor_input, &lookup)
        == OPENJ7_CALIBRATION_OK);
    assert(read_cycle_fill_code(&reader, &lookup, &code_values) == 0U);
    assert(coordinates.curve_index == 0xA5U
        && coordinates.curve_fraction == 0xA5U
        && coordinates.load_index == 0xA5U
        && coordinates.packed_load_coordinate == 0xA5U);
    assert(openj7_cycle_fill_coordinates_from_inputs(&sensor_input, 0)
        == OPENJ7_CALIBRATION_INVALID_ARGUMENT);
    assert(openj7_cycle_fill_coordinates_from_samples(0, &code_values,
        &coordinates) == OPENJ7_CALIBRATION_INVALID_ARGUMENT);
}

static void map_samples_feed_the_weighted_stage(void)
{
    uint8_t primary_map[OPENJ7_MAP16_CELL_COUNT];
    uint8_t secondary_map[OPENJ7_MAP16_CELL_COUNT];
    map_reader reader_76ef = {0};
    map_reader reader_75ef = {0};
    uint16_t sum = 0xA55AU;

    reader_76ef.cells = primary_map;
    reader_75ef.cells = secondary_map;
    memset(primary_map, 10, sizeof(primary_map));
    memset(secondary_map, 20, sizeof(secondary_map));
    assert(openj7_cycle_fill_read_weighted_maps(0x23U, read_cells,
        &reader_76ef, read_cells, &reader_75ef, &sum) == OPENJ7_CALIBRATION_OK);
    assert(sum == 720U);
    assert(reader_76ef.reads == 1U && reader_75ef.reads == 1U);
    assert(reader_76ef.last_offsets[0] == 38U
        && reader_76ef.last_offsets[1] == 39U
        && reader_76ef.last_offsets[2] == 54U
        && reader_76ef.last_offsets[3] == 55U);
    assert(reader_75ef.last_offsets[0] == 37U
        && reader_75ef.last_offsets[1] == 38U
        && reader_75ef.last_offsets[2] == 53U
        && reader_75ef.last_offsets[3] == 54U);

    reader_75ef.fail = 1U;
    sum = 0xA55AU;
    assert(openj7_cycle_fill_read_weighted_maps(0x23U, read_cells,
        &reader_76ef, read_cells, &reader_75ef, &sum)
        == OPENJ7_CALIBRATION_READ_FAILED);
    assert(sum == 0xA55AU);
    assert(reader_76ef.reads == 2U && reader_75ef.reads == 2U);

    assert(openj7_cycle_fill_read_weighted_maps(0xF1U, read_cells,
        &reader_76ef, read_cells, &reader_75ef, &sum)
        == OPENJ7_CALIBRATION_INVALID_AXIS);
}

static void runtime_cycle_fill_reads_active_ram_maps(void)
{
    uint8_t defaults_76ef[OPENJ7_MAP16_CELL_COUNT];
    uint8_t defaults_75ef[OPENJ7_MAP16_CELL_COUNT];
    openj7_calibration_map maps[2] = {{0U, 0U, 0}, {0U, 0U, 0}};
    uint8_t pool[2U * OPENJ7_MAP16_CELL_COUNT] = {0U};
    const uint8_t updated_cells[2] = {30U, 30U};
    uint16_t sum = 0xA55AU;
    uint16_t generation_76ef = 0xFFFFU;
    uint16_t generation_75ef = 0xFFFFU;
    uint16_t write_generation = 0xFFFFU;
    critical_state critical = {0U, 0U, 0U};
    openj7_calibration_bank bank = {0};

    memset(defaults_76ef, 10, sizeof(defaults_76ef));
    memset(defaults_75ef, 20, sizeof(defaults_75ef));
    maps[0].id = 0x76EFU;
    maps[0].size = (uint16_t)sizeof(defaults_76ef);
    maps[0].nonvolatile_defaults = defaults_76ef;
    maps[1].id = 0x75EFU;
    maps[1].size = (uint16_t)sizeof(defaults_75ef);
    maps[1].nonvolatile_defaults = defaults_75ef;
    assert(openj7_calibration_bank_init(&bank, maps, 2U, pool,
        (uint16_t)sizeof(pool), enter_critical, leave_critical, &critical)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, 0x76EFU)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, 0x75EFU)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_cycle_fill_map_sum(&bank, 0x76EFU,
        0x75EFU, 0x00U, &sum, &generation_76ef, &generation_75ef)
        == OPENJ7_CALIBRATION_OK);
    assert(sum == 720U && generation_76ef == 0U && generation_75ef == 0U);

    assert(openj7_calibration_write(&bank, 0x76EFU, 6U,
        &updated_cells[0], 1U, &write_generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_write(&bank, 0x76EFU, 7U,
        &updated_cells[1], 1U, &write_generation) == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_ram_cycle_fill_map_sum(&bank, 0x76EFU,
        0x75EFU, 0x00U, &sum, &generation_76ef, &generation_75ef)
        == OPENJ7_CALIBRATION_OK);
    assert(sum == 880U && generation_76ef == 2U && generation_75ef == 0U);
    assert(defaults_76ef[0] == 10U && defaults_76ef[6] == 10U
        && defaults_76ef[7] == 10U && defaults_75ef[0] == 20U);
    assert(critical.depth == 0U && critical.enters == critical.leaves);
}

static void runtime_cycle_fill_calculates_from_active_ram_maps(void)
{
    uint8_t defaults_76ef[OPENJ7_MAP16_CELL_COUNT];
    uint8_t defaults_75ef[OPENJ7_MAP16_CELL_COUNT];
    uint8_t correction_curve[256U] = {0U};
    openj7_calibration_map maps[3] = {{0U, 0U, 0}, {0U, 0U, 0},
        {0U, 0U, 0}};
    uint8_t pool[2U * OPENJ7_MAP16_CELL_COUNT + sizeof(correction_curve)] =
        {0U};
    openj7_cycle_fill_request request;
    openj7_cycle_fill_result result = {0xA55AU, 0xFFFFU, 0xFFFFU,
        0xFFFFU};
    openj7_cycle_fill_inputs sensor_input = {0U, 0x80U, 0x34U,
        0xC0U, 0x48U};
    openj7_cycle_fill_lookup lookup;
    openj7_cycle_fill_samples code_values;
    openj7_cycle_fill_coordinates coordinates;
    cycle_fill_code_reader code_reader = {{0U}, {0U}, 0U, 0U, {0U}, 0U};
    critical_state critical = {0U, 0U, 0U};
    openj7_calibration_bank bank = {0};

    memset(defaults_76ef, 10, sizeof(defaults_76ef));
    memset(defaults_75ef, 20, sizeof(defaults_75ef));
    correction_curve[7] = 10U;
    correction_curve[8] = 20U;
    maps[0].id = 0x76EFU;
    maps[0].size = (uint16_t)sizeof(defaults_76ef);
    maps[0].nonvolatile_defaults = defaults_76ef;
    maps[1].id = 0x75EFU;
    maps[1].size = (uint16_t)sizeof(defaults_75ef);
    maps[1].nonvolatile_defaults = defaults_75ef;
    maps[2].id = 0x63ACU;
    maps[2].size = (uint16_t)sizeof(correction_curve);
    maps[2].nonvolatile_defaults = correction_curve;
    request.primary_map_id = 0x76EFU;
    request.secondary_map_id = 0x75EFU;
    request.correction_curve_id = 0x63ACU;
    request.packed_load_coordinate = 0x23U;
    request.mode_gate_set = 0U;
    request.multiplier = 0xFFU;
    request.correction_curve_index = 7U;
    request.correction_curve_fraction = 0x80U;
    request.table_control_byte = 0U;
    request.state_slot_a = 0U;
    request.state_slot_b = 0U;
    request.state_slot_c_low = 0U;
    request.state_slot_c_high = 0U;
    assert(openj7_calibration_bank_init(&bank, maps, 3U, pool,
        (uint16_t)sizeof(pool), enter_critical, leave_critical, &critical)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, 0x76EFU)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, 0x75EFU)
        == OPENJ7_CALIBRATION_OK);
    assert(openj7_calibration_capture(&bank, 0x63ACU)
        == OPENJ7_CALIBRATION_OK);

    assert(openj7_calibration_ram_cycle_fill_calculate(&bank, &request,
        &result) == OPENJ7_CALIBRATION_OK);
    assert(result.cycle_fill == 42U);
    assert(result.generation_76ef == 0U && result.generation_75ef == 0U
        && result.generation_curve == 0U);

    code_reader.curve[0] = 0x14U + 37U;
    code_reader.curve[1] = 0x14U + 37U;
    for (unsigned int i = 0U; i < 256U; ++i) {
        code_reader.load_map[i] = 0xC6U;
    }
    assert(openj7_cycle_fill_coordinates_from_inputs(&sensor_input, &lookup)
        == OPENJ7_CALIBRATION_OK);
    code_reader.read_count = 0U;
    assert(read_cycle_fill_code(&code_reader, &lookup, &code_values));
    assert(openj7_cycle_fill_coordinates_from_samples(&lookup, &code_values,
        &coordinates) == OPENJ7_CALIBRATION_OK);
    request.packed_load_coordinate = coordinates.packed_load_coordinate;
    request.correction_curve_index = coordinates.curve_index;
    request.correction_curve_fraction = coordinates.curve_fraction;
    assert(openj7_calibration_ram_cycle_fill_calculate(&bank, &request,
        &result) == OPENJ7_CALIBRATION_OK);
    assert(result.cycle_fill == 39U && code_reader.read_count == 3U);
    request.packed_load_coordinate = 0x23U;
    request.correction_curve_index = 7U;
    request.correction_curve_fraction = 0x80U;

    result.cycle_fill = 0xA55AU;
    code_reader.fail = 1U;
    code_reader.fail_address = 0x7208U + 0x39U;
    code_reader.read_count = 0U;
    assert(read_cycle_fill_code(&code_reader, &lookup, &code_values) == 0U);
    assert(result.cycle_fill == 0xA55AU);
    code_reader.fail = 0U;

    request.mode_gate_set = 1U;
    request.multiplier = 0x80U;
    request.table_control_byte = 0x04U;
    request.state_slot_c_low = 0x88U;
    request.state_slot_c_high = 0x13U;
    assert(openj7_calibration_ram_cycle_fill_calculate(&bank, &request,
        &result) == OPENJ7_CALIBRATION_OK);
    assert(result.cycle_fill == 10U);

    result.cycle_fill = 0xA55AU;
    result.generation_curve = 0xFFFFU;
    request.correction_curve_index = 0xFFU;
    request.correction_curve_fraction = 0U;
    assert(openj7_calibration_ram_cycle_fill_calculate(&bank, &request,
        &result) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(result.cycle_fill == 0xA55AU
        && result.generation_curve == 0xFFFFU);
    assert(critical.depth == 0U && critical.enters == critical.leaves);
}

static uint8_t reference_lerp(uint8_t start, uint8_t end, uint8_t factor)
{
    uint16_t delta = end >= start ? (uint16_t)(end - start)
        : (uint16_t)(start - end);
    uint8_t contribution = (uint8_t)((delta * factor) >> 8);

    return end >= start ? (uint8_t)(start + contribution)
        : (uint8_t)(start - contribution);
}

static void cycle_fill_blends_two_q8_stages(void)
{
    static const uint8_t endpoints[][3] = {
        {10U, 230U, 200U},
        {220U, 30U, 40U},
        {0U, 255U, 0U},
        {255U, 0U, 255U}
    };
    uint8_t case_index;

    for (case_index = 0U;
         case_index < sizeof(endpoints) / sizeof(endpoints[0]);
         ++case_index) {
        for (unsigned int map_factor = 0U; map_factor <= 0xFFU;
             ++map_factor) {
            for (unsigned int secondary_factor = 0U;
                 secondary_factor <= 0xFFU; ++secondary_factor) {
                uint8_t first = reference_lerp(endpoints[case_index][0],
                    endpoints[case_index][1], (uint8_t)map_factor);
                uint8_t expected = reference_lerp(endpoints[case_index][2],
                    first, (uint8_t)secondary_factor);
                assert(openj7_cycle_fill_blend_enrichment(
                    endpoints[case_index][0], endpoints[case_index][1],
                    (uint8_t)map_factor, endpoints[case_index][2],
                    (uint8_t)secondary_factor) == expected);
            }
        }
    }
}

static void mode_multiplier_matches_the_c509_mdu_path(void)
{
    for (unsigned int primary_map = 0U; primary_map <= 0xFFU; ++primary_map) {
        for (unsigned int secondary_map = 0U; secondary_map <= 0xFFU;
             ++secondary_map) {
            uint16_t weighted_sum = openj7_cycle_fill_weighted_map_total(
                (uint8_t)primary_map, (uint8_t)secondary_map);

            assert(openj7_cycle_fill_apply_mode_gain(weighted_sum,
                0U, 0xFFU) == weighted_sum);
            for (unsigned int multiplier = 0U; multiplier <= 0xFFU;
                 ++multiplier) {
                uint32_t mdu_factor = multiplier + 0x80U;
                uint16_t expected = (uint16_t)(((uint32_t)weighted_sum
                    * mdu_factor) >> 9U);

                assert(openj7_cycle_fill_apply_mode_gain(weighted_sum,
                    1U, (uint8_t)multiplier) == expected);
            }
        }
    }
}

static void base_fill_composes_maps_mode_scale_and_curve(void)
{
    uint8_t primary_map[OPENJ7_MAP16_CELL_COUNT];
    uint8_t secondary_map[OPENJ7_MAP16_CELL_COUNT];
    map_reader reader_76ef = {0};
    map_reader reader_75ef = {0};
    curve_reader correction = {10U, 20U, 0U, {0U, 0U}};
    uint16_t base_fill = 0xA55AU;

    reader_76ef.cells = primary_map;
    reader_75ef.cells = secondary_map;
    memset(primary_map, 10, sizeof(primary_map));
    memset(secondary_map, 20, sizeof(secondary_map));

    assert(openj7_cycle_fill_calculate_base(0x23U, 0U, 0xFFU,
        7U, 0x80U, read_cells, &reader_76ef, read_cells, &reader_75ef,
        read_curve_cells, &correction, &base_fill) == OPENJ7_CALIBRATION_OK);
    assert(base_fill == 42U);
    assert(correction.offsets[0] == 7U && correction.offsets[1] == 8U);
    assert(reader_76ef.last_offsets[0] == 38U
        && reader_75ef.last_offsets[0] == 37U);

    assert(openj7_cycle_fill_calculate_base(0x23U, 1U, 0x80U,
        7U, 0x80U, read_cells, &reader_76ef, read_cells, &reader_75ef,
        read_curve_cells, &correction, &base_fill) == OPENJ7_CALIBRATION_OK);
    assert(base_fill == 21U);

    correction.fail = 1U;
    base_fill = 0xA55AU;
    assert(openj7_cycle_fill_calculate_base(0x23U, 0U, 0U,
        7U, 0U, read_cells, &reader_76ef, read_cells, &reader_75ef,
        read_curve_cells, &correction, &base_fill) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(base_fill == 0xA55AU);

    correction.fail = 0U;
    reader_75ef.fail = 1U;
    assert(openj7_cycle_fill_calculate_base(0x23U, 0U, 0U,
        7U, 0U, read_cells, &reader_76ef, read_cells, &reader_75ef,
        read_curve_cells, &correction, &base_fill) == OPENJ7_CALIBRATION_READ_FAILED);
    assert(base_fill == 0xA55AU);
}

static void runtime_ratio_gates_and_retains_quotient_low_word(void)
{
    static const uint16_t base_values[] = {
        0U, 1U, 255U, 256U, 4096U, 10164U, 32768U, 65535U
    };
    size_t base_index;

    for (base_index = 0U;
         base_index < sizeof(base_values) / sizeof(base_values[0]);
         ++base_index) {
        uint16_t base = base_values[base_index];

        assert(openj7_cycle_fill_apply_runtime_scale(base, 0x00U,
            0x00U, 0x00U, 0x10U, 0x27U) == base);
        assert(openj7_cycle_fill_apply_runtime_scale(base, 0x04U,
            0x40U, 0x00U, 0x10U, 0x27U) == base);
        assert(openj7_cycle_fill_apply_runtime_scale(base, 0x04U,
            0x00U, 0x40U, 0x10U, 0x27U) == base);
        assert(openj7_cycle_fill_apply_runtime_scale(base, 0x04U,
            0x00U, 0x00U, 0x10U, 0x27U) == base);

        for (unsigned int ratio = 0U; ratio <= 0xFFFFU; ++ratio) {
            uint32_t full_quotient = ((uint32_t)base * ratio) / 10000UL;
            uint16_t expected = (uint16_t)full_quotient;
            uint8_t low = (uint8_t)ratio;
            uint8_t high = (uint8_t)(ratio >> 8U);

            assert(openj7_cycle_fill_apply_runtime_scale(base, 0x04U,
                0U, 0U, low, high) == expected);
        }
    }
}

int main(void)
{
    for (unsigned int primary_map = 0U; primary_map <= 0xFFU; ++primary_map) {
        for (unsigned int secondary_map = 0U; secondary_map <= 0xFFU; ++secondary_map) {
            uint16_t expected = (uint16_t)(primary_map * 8U
                + secondary_map * 32U);
            assert(openj7_cycle_fill_weighted_map_total((uint8_t)primary_map,
                (uint8_t)secondary_map) == expected);
        }
    }
    map_samples_feed_the_weighted_stage();
    runtime_cycle_fill_reads_active_ram_maps();
    runtime_cycle_fill_calculates_from_active_ram_maps();
    cycle_fill_sensor_coordinates_follow_observed_producers();
    mode_multiplier_matches_the_c509_mdu_path();
    base_fill_composes_maps_mode_scale_and_curve();
    runtime_ratio_gates_and_retains_quotient_low_word();
    cycle_fill_blends_two_q8_stages();
    return 0;
}
