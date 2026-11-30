#include "openj7/cycle_fill.h"

#include "openj7/byte_interpolation.h"
#include "openj7/math_primitives.h"

openj7_calibration_status openj7_cycle_fill_coordinates_from_inputs(
    const openj7_cycle_fill_inputs *sensor_input,
    openj7_cycle_fill_lookup *lookup)
{
    uint8_t load_index;
    uint8_t load_delta;
    uint8_t multiplier;
    uint8_t multiplicand_low;
    uint8_t multiplicand_high;
    uint8_t product_low = 0U;
    uint8_t product_high = 0U;
    uint8_t previous_low;
    uint8_t bit_index;

    if (sensor_input == 0 || lookup == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    lookup->curve_position =
        (uint8_t)(sensor_input->raw_curve_input >> 3U);
    lookup->curve_fraction =
        (uint8_t)(sensor_input->raw_curve_input << 5U);
    if (sensor_input->raw_load_input < sensor_input->load_origin) {
        load_index = 0U;
    } else {
        load_delta = (uint8_t)(sensor_input->raw_load_input
            - sensor_input->load_origin);
        /* Avoid the target's heavier generic 16-bit multiply helper. */
        multiplier = load_delta;
        multiplicand_low = sensor_input->load_scale;
        multiplicand_high = 0U;
        for (bit_index = 0U; bit_index < 8U; ++bit_index) {
            if ((multiplier & 1U) != 0U) {
                previous_low = product_low;
                product_low = (uint8_t)(product_low + multiplicand_low);
                product_high = (uint8_t)(product_high
                    + multiplicand_high
                    + (uint8_t)(product_low < previous_low));
            }
            multiplier = (uint8_t)(multiplier >> 1U);
            multiplicand_high = (uint8_t)(
                (uint8_t)(multiplicand_high << 1U)
                | (uint8_t)(multiplicand_low >> 7U));
            multiplicand_low = (uint8_t)(multiplicand_low << 1U);
        }
        load_index = product_high;
        if (load_index > sensor_input->load_limit) {
            load_index = sensor_input->load_limit;
        }
    }
    lookup->load_index = load_index;
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_cycle_fill_coordinates_from_samples(
    const openj7_cycle_fill_lookup *lookup,
    const openj7_cycle_fill_samples *code_values,
    openj7_cycle_fill_coordinates *coordinates)
{
    uint8_t curve_output;

    if (lookup == 0 || code_values == 0 || coordinates == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    curve_output = openj7_interpolate_byte_pair(code_values->curve_lower,
        code_values->curve_upper, lookup->curve_fraction);
    if (curve_output >= 0x14U) {
        curve_output = (uint8_t)(curve_output - 0x14U);
    } else {
        curve_output = 0U;
    }
    coordinates->curve_index = (uint8_t)(curve_output / 5U);
    if (coordinates->curve_index > 0x24U) {
        coordinates->curve_index = 0x24U;
    }
    coordinates->curve_fraction =
        (uint8_t)((curve_output % 5U) * 0x33U);
    coordinates->load_index = lookup->load_index;
    coordinates->packed_load_coordinate = code_values->packed_load_coordinate;
    return OPENJ7_CALIBRATION_OK;
}

uint16_t openj7_cycle_fill_weighted_map_total(uint8_t primary_map_value,
    uint8_t secondary_map_value)
{
    return (uint16_t)((uint16_t)primary_map_value * 8U
        + (uint16_t)secondary_map_value * 32U);
}

openj7_calibration_status openj7_cycle_fill_read_weighted_maps(
    uint8_t packed_load_coordinate, openj7_table_read_corners_fn read_primary_map,
    void *primary_context, openj7_table_read_corners_fn read_secondary_map,
    void *secondary_context, uint16_t *weighted_sum)
{
    uint8_t primary_map_value;
    uint8_t secondary_map_value;
    openj7_calibration_status status;

    if (read_primary_map == 0 || read_secondary_map == 0 || weighted_sum == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    status = openj7_table16_sample_packed_with_reader(0x65U, packed_load_coordinate,
        read_primary_map, primary_context, &primary_map_value);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }

    status = openj7_table16_sample_packed_with_reader(0x55U, packed_load_coordinate,
        read_secondary_map, secondary_context, &secondary_map_value);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }

    *weighted_sum = openj7_cycle_fill_weighted_map_total(primary_map_value,
        secondary_map_value);
    return OPENJ7_CALIBRATION_OK;
}

uint16_t openj7_cycle_fill_apply_mode_gain(uint16_t weighted_sum,
    uint8_t mode_gate_set, uint8_t multiplier)
{
    uint16_t rounded_multiplier;
    uint32_t product;

    if (mode_gate_set == 0U) {
        return weighted_sum;
    }

    rounded_multiplier = (uint16_t)multiplier + 0x80U;
    product = (uint32_t)weighted_sum * rounded_multiplier;
    return (uint16_t)(product >> 9U);
}

uint16_t openj7_cycle_fill_apply_correction_gain(uint16_t mode_adjusted_sum,
    uint8_t correction_factor)
{
    uint32_t product = (uint32_t)mode_adjusted_sum * correction_factor;

    return (uint16_t)(product >> 8U);
}

openj7_calibration_status openj7_cycle_fill_calculate_base(
    uint8_t packed_load_coordinate, uint8_t mode_gate_set, uint8_t multiplier,
    uint8_t correction_curve_index, uint8_t correction_curve_fraction,
    openj7_table_read_corners_fn read_primary_map, void *primary_context,
    openj7_table_read_corners_fn read_secondary_map, void *secondary_context,
    openj7_curve_read_neighbors_fn read_correction_curve,
    void *correction_curve_context, uint16_t *base_fill)
{
    uint16_t weighted_sum;
    uint16_t mode_adjusted_sum;
    uint16_t curve_offsets[2];
    uint8_t curve_values[2];
    uint8_t correction_factor;
    openj7_calibration_status status;

    if (read_correction_curve == 0 || base_fill == 0) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    status = openj7_cycle_fill_read_weighted_maps(packed_load_coordinate,
        read_primary_map, primary_context, read_secondary_map, secondary_context,
        &weighted_sum);
    if (status != OPENJ7_CALIBRATION_OK) {
        return status;
    }
    mode_adjusted_sum = openj7_cycle_fill_apply_mode_gain(weighted_sum,
        mode_gate_set, multiplier);

    curve_offsets[0] = correction_curve_index;
    curve_offsets[1] = (uint16_t)correction_curve_index + 1U;
    if (read_correction_curve(correction_curve_context, curve_offsets,
            curve_values) == 0U) {
        return OPENJ7_CALIBRATION_READ_FAILED;
    }
    correction_factor = openj7_interpolate_byte_pair(curve_values[0],
        curve_values[1], correction_curve_fraction);
    *base_fill = openj7_cycle_fill_apply_correction_gain(mode_adjusted_sum,
        correction_factor);
    return OPENJ7_CALIBRATION_OK;
}

uint16_t openj7_cycle_fill_apply_runtime_scale(uint16_t base_fill,
    uint8_t table_control_byte, uint8_t state_slot_a, uint8_t state_slot_b,
    uint8_t state_slot_c_low, uint8_t state_slot_c_high)
{
    uint16_t ratio;
    uint32_t quotient;

    if ((table_control_byte & 0x04U) == 0U || (state_slot_a & 0x40U) != 0U
        || (state_slot_b & 0x40U) != 0U) {
        return base_fill;
    }

    ratio = (uint16_t)(((uint16_t)state_slot_c_high << 8U) | state_slot_c_low);
    quotient = ((uint32_t)base_fill * ratio) / 10000UL;
    return (uint16_t)quotient;
}

uint8_t openj7_cycle_fill_blend_enrichment(uint8_t initial_value,
    uint8_t secondary_value, uint8_t map_factor, uint8_t tertiary_value,
    uint8_t secondary_factor)
{
    uint8_t first_blend = openj7_blend_byte_delta_floor(initial_value,
        secondary_value, map_factor);

    return openj7_blend_byte_delta_floor(tertiary_value, first_blend,
        secondary_factor);
}
