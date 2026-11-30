#include "openj7/calibration_ram_grid.h"

#include "openj7/cycle_fill.h"

typedef struct openj7_calibration_grid_reader_context {
    openj7_calibration_bank *bank;
    uint16_t map_id;
    uint16_t *generation;
} openj7_calibration_grid_reader_context;

/* Foreground-only scratch keeps 8051 IDATA stack usage bounded. */
static openj7_calibration_segment map16_segments_scratch[4];
static uint8_t map16_values_scratch[4];

static uint8_t read_values_from_ram_bank(void *context,
    const uint16_t *offsets, uint8_t *values, uint8_t count)
{
    openj7_calibration_grid_reader_context *reader =
        (openj7_calibration_grid_reader_context *)context;
    openj7_calibration_segment segments[4];
    uint16_t generation;
    uint8_t i;

    if (reader == 0 || reader->bank == 0 || offsets == 0 || values == 0
        || count == 0U || count > 4U) {
        return 0U;
    }
    for (i = 0U; i < count; ++i) {
        segments[i].offset = offsets[i];
        segments[i].length = 1U;
        segments[i].destination = &values[i];
    }
    if (openj7_calibration_readv(reader->bank, reader->map_id, segments, count,
            &generation) != OPENJ7_CALIBRATION_OK) {
        return 0U;
    }
    if (reader->generation != 0) {
        *reader->generation = generation;
    }
    return 1U;
}

static uint8_t read_cells_from_ram_bank(void *context,
    const uint16_t offsets[4], uint8_t values[4]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    return read_values_from_ram_bank(context, offsets, values, 4U);
}

static uint8_t read_curve_from_ram_bank(void *context,
    const uint16_t offsets[2], uint8_t values[2]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    return read_values_from_ram_bank(context, offsets, values, 2U);
}

static uint8_t read_map16_from_ram_bank(void *context,
    const uint16_t offsets[4], uint8_t values[4]) OPENJ7_GRID_CALLBACK_REENTRANT
{
    return read_values_from_ram_bank(context, offsets, values, 4U);
}

static openj7_calibration_status sample_ram_map16_direct(
    openj7_calibration_bank *bank, uint16_t map_id, uint8_t packed_x,
    uint8_t packed_y, uint8_t *result, uint16_t *generation)
{
    openj7_calibration_segment *segments = map16_segments_scratch;
    uint8_t *values = map16_values_scratch;
    uint8_t x = (uint8_t)(packed_x >> 4U);
    uint8_t fx = (uint8_t)(packed_x & 0x0FU);
    uint8_t y = (uint8_t)(packed_y >> 4U);
    uint8_t fy = (uint8_t)(packed_y & 0x0FU);
    uint8_t x_next;
    uint8_t y_next;
    uint16_t observed_generation;
    uint16_t x0_weight;
    uint16_t x1_weight;
    uint16_t y0_weight;
    uint16_t y1_weight;
    uint16_t weighted_sum;
    uint8_t i;

    if (bank == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (x >= 16U || y >= 16U
        || (x == 15U && fx != 0U) || (y == 15U && fy != 0U)) {
        return OPENJ7_CALIBRATION_INVALID_AXIS;
    }

    x_next = (uint8_t)(x + (fx != 0U ? 1U : 0U));
    y_next = (uint8_t)(y + (fy != 0U ? 1U : 0U));
    segments[0].offset = (uint16_t)y * 16U + x;
    segments[1].offset = (uint16_t)y * 16U + x_next;
    segments[2].offset = (uint16_t)y_next * 16U + x;
    segments[3].offset = (uint16_t)y_next * 16U + x_next;
    for (i = 0U; i < 4U; ++i) {
        segments[i].length = 1U;
        segments[i].destination = &values[i];
    }
    if (openj7_calibration_readv(bank, map_id, segments, 4U,
            &observed_generation) != OPENJ7_CALIBRATION_OK) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }

    x0_weight = (uint16_t)(16U - fx);
    x1_weight = fx;
    y0_weight = (uint16_t)(16U - fy);
    y1_weight = fy;
    weighted_sum = (uint16_t)values[0] * x0_weight * y0_weight
        + (uint16_t)values[1] * x1_weight * y0_weight
        + (uint16_t)values[2] * x0_weight * y1_weight
        + (uint16_t)values[3] * x1_weight * y1_weight;
    *result = (uint8_t)(weighted_sum >> 8U);
    if (generation != 0) {
        *generation = observed_generation;
    }
    return OPENJ7_CALIBRATION_OK;
}

static openj7_calibration_status sample_ram_table(openj7_calibration_bank *bank,
    uint16_t map_id, uint8_t packed_x, uint8_t packed_y, uint8_t dimensions,
    uint8_t *result, uint16_t *generation)
{
    openj7_calibration_grid_reader_context reader;
    uint16_t observed_generation;
    openj7_calibration_status status;

    if (bank == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (dimensions == 16U) {
        return sample_ram_map16_direct(bank, map_id, packed_x, packed_y,
            result, generation);
    }
    reader.bank = bank;
    reader.map_id = map_id;
    reader.generation = &observed_generation;
    if (dimensions == 32U) {
        status = openj7_table32_sample_packed_with_reader(packed_x, packed_y,
            read_map16_from_ram_bank, &reader, result);
    } else {
        status = openj7_table32x16_sample_packed_with_reader(packed_x,
            packed_y, read_map16_from_ram_bank, &reader, result);
    }
    if (status == OPENJ7_CALIBRATION_OK && generation != 0) {
        *generation = observed_generation;
    }
    return status;
}

openj7_calibration_status openj7_calibration_ram_grid_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    const openj7_grid_view *grid, uint16_t x, uint16_t y,
    int32_t raw_scale_q16, int32_t raw_offset_q16, int32_t *result_q16,
    uint16_t *generation)
{
    openj7_calibration_grid_reader_context reader;

    if (bank == 0 || grid == 0 || result_q16 == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    reader.bank = bank;
    reader.map_id = map_id;
    reader.generation = generation;
    return openj7_grid_sample_with_reader(grid, x, y, raw_scale_q16,
        raw_offset_q16, read_cells_from_ram_bank, &reader, result_q16);
}

openj7_calibration_status openj7_calibration_ram_curve_sample(
    openj7_calibration_bank *bank, uint16_t map_id, const uint16_t *axis,
    size_t count, uint16_t input, int32_t raw_scale_q16,
    int32_t raw_offset_q16, int32_t *result_q16, uint16_t *generation)
{
    openj7_calibration_grid_reader_context reader;

    if (bank == 0 || axis == 0 || result_q16 == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    reader.bank = bank;
    reader.map_id = map_id;
    reader.generation = generation;
    return openj7_curve_sample_with_reader(axis, count, input, raw_scale_q16,
        raw_offset_q16, read_curve_from_ram_bank, &reader, result_q16);
}

openj7_calibration_status openj7_calibration_ram_map16_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result,
    uint16_t *generation)
{
    return sample_ram_map16_direct(bank, map_id, packed_x, packed_y, result,
        generation);
}

openj7_calibration_status openj7_calibration_ram_cycle_fill_map_sum(
    openj7_calibration_bank *bank, uint16_t primary_map_id,
    uint16_t secondary_map_id, uint8_t packed_load_coordinate,
    uint16_t *weighted_sum,
    uint16_t *generation_76ef, uint16_t *generation_75ef)
{
    uint8_t primary_map_value;
    uint8_t secondary_map_value;
    uint16_t observed_generation_76ef;
    uint16_t observed_generation_75ef;
    openj7_calibration_status status;

    if (bank == 0 || weighted_sum == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    status = openj7_calibration_ram_map16_sample(bank, primary_map_id, 0x65U,
        packed_load_coordinate, &primary_map_value,
        &observed_generation_76ef);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }
    status = openj7_calibration_ram_map16_sample(bank, secondary_map_id, 0x55U,
        packed_load_coordinate, &secondary_map_value,
        &observed_generation_75ef);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }

    *weighted_sum = openj7_cycle_fill_weighted_map_total(primary_map_value,
        secondary_map_value);
    if (generation_76ef != 0) {
        *generation_76ef = observed_generation_76ef;
    }
    if (generation_75ef != 0) {
        *generation_75ef = observed_generation_75ef;
    }
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_ram_cycle_fill_calculate(
    openj7_calibration_bank *bank, const openj7_cycle_fill_request *request,
    openj7_cycle_fill_result *result)
{
    uint16_t weighted_sum;
    uint16_t observed_generation_76ef;
    uint16_t observed_generation_75ef;
    uint16_t observed_generation_curve;
    uint8_t correction_factor;
    openj7_calibration_status calibration_status;
    openj7_calibration_status grid_status;

    if (bank == 0 || request == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    grid_status = openj7_calibration_ram_cycle_fill_map_sum(bank,
        request->primary_map_id, request->secondary_map_id,
        request->packed_load_coordinate,
        &weighted_sum,
        &observed_generation_76ef, &observed_generation_75ef);
    if (grid_status != OPENJ7_CALIBRATION_OK) {
        return grid_status;
    }

    weighted_sum = openj7_cycle_fill_apply_mode_gain(weighted_sum,
        request->mode_gate_set, request->multiplier);
    calibration_status = openj7_calibration_ram_byte_curve_sample(bank,
        request->correction_curve_id, request->correction_curve_index,
        request->correction_curve_fraction, &correction_factor,
        &observed_generation_curve);
    if (calibration_status != OPENJ7_CALIBRATION_OK) {
        return calibration_status == OPENJ7_CALIBRATION_INVALID_ARGUMENT
            ? OPENJ7_CALIBRATION_INVALID_ARGUMENT : OPENJ7_CALIBRATION_READ_FAILED;
    }

    weighted_sum = openj7_cycle_fill_apply_correction_gain(weighted_sum,
        correction_factor);
    weighted_sum = openj7_cycle_fill_apply_runtime_scale(weighted_sum,
        request->table_control_byte, request->state_slot_a, request->state_slot_b,
        request->state_slot_c_low, request->state_slot_c_high);

    result->cycle_fill = weighted_sum;
    result->generation_76ef = observed_generation_76ef;
    result->generation_75ef = observed_generation_75ef;
    result->generation_curve = observed_generation_curve;
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_ram_map32_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result,
    uint16_t *generation)
{
    return sample_ram_table(bank, map_id, packed_x, packed_y, 32U, result,
        generation);
}

openj7_calibration_status openj7_calibration_ram_map32x16_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result,
    uint16_t *generation)
{
    return sample_ram_table(bank, map_id, packed_x, packed_y, 33U, result,
        generation);
}

openj7_calibration_status openj7_calibration_ram_byte_curve_sample(
    openj7_calibration_bank *bank, uint16_t map_id, uint8_t lower_index,
    uint8_t fraction, uint8_t *result, uint16_t *generation)
{
    openj7_calibration_segment segments[2];
    uint8_t values[2];
    uint16_t observed_generation;
    openj7_calibration_status status;

    if (bank == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    segments[0].offset = lower_index;
    segments[0].length = 1U;
    segments[0].destination = &values[0];
    segments[1].offset = (uint16_t)lower_index + 1U;
    segments[1].length = 1U;
    segments[1].destination = &values[1];
    status = openj7_calibration_readv(bank, map_id, segments, 2U,
        &observed_generation);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }
    *result = openj7_interpolate_byte_pair(values[0], values[1], fraction);
    if (generation != 0) {
        *generation = observed_generation;
    }
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_ram_curve32_packed_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_input, uint8_t *result, uint16_t *generation)
{
    openj7_calibration_grid_reader_context reader;
    uint16_t observed_generation;
    openj7_calibration_status status;

    if (bank == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    reader.bank = bank;
    reader.map_id = map_id;
    reader.generation = &observed_generation;
    status = openj7_curve32_sample_packed_with_reader(packed_input,
        read_curve_from_ram_bank, &reader, result);
    if (status == OPENJ7_CALIBRATION_OK && generation != 0) {
        *generation = observed_generation;
    }
    return status;
}

openj7_calibration_status openj7_calibration_ram_curve_step5_sample(
    openj7_calibration_bank *bank, uint16_t map_id, size_t count,
    uint8_t input, uint8_t *result, uint16_t *generation)
{
    openj7_calibration_grid_reader_context reader;
    uint16_t observed_generation;
    openj7_calibration_status status;

    if (bank == 0 || result == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    reader.bank = bank;
    reader.map_id = map_id;
    reader.generation = &observed_generation;
    status = openj7_curve_step5_sample_with_reader(count, input,
        read_curve_from_ram_bank, &reader, result);
    if (status == OPENJ7_CALIBRATION_OK && generation != 0) {
        *generation = observed_generation;
    }
    return status;
}
