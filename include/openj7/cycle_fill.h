#ifndef OPENJ7_CYCLE_FILL_H
#define OPENJ7_CYCLE_FILL_H

#include "openj7/table_lookup.h"
#include "openj7/types.h"

typedef struct openj7_cycle_fill_samples {
    uint8_t curve_lower;
    uint8_t curve_upper;
    uint8_t packed_load_coordinate;
} openj7_cycle_fill_samples;

typedef struct openj7_cycle_fill_inputs {
    uint8_t raw_curve_input;
    uint8_t raw_load_input;
    uint8_t load_origin;
    uint8_t load_scale;
    uint8_t load_limit;
} openj7_cycle_fill_inputs;

typedef struct openj7_cycle_fill_lookup {
    uint8_t curve_position;
    uint8_t curve_fraction;
    uint8_t load_index;
} openj7_cycle_fill_lookup;

typedef struct openj7_cycle_fill_coordinates {
    uint8_t curve_index;
    uint8_t curve_fraction;
    uint8_t load_index;
    uint8_t packed_load_coordinate;
} openj7_cycle_fill_coordinates;

openj7_calibration_status openj7_cycle_fill_coordinates_from_inputs(
    const openj7_cycle_fill_inputs *inputs, openj7_cycle_fill_lookup *lookup);
openj7_calibration_status openj7_cycle_fill_coordinates_from_samples(
    const openj7_cycle_fill_lookup *lookup,
    const openj7_cycle_fill_samples *samples,
    openj7_cycle_fill_coordinates *coordinates);
uint16_t openj7_cycle_fill_weighted_map_total(uint8_t primary_map_value,
    uint8_t secondary_map_value);
openj7_calibration_status openj7_cycle_fill_read_weighted_maps(
    uint8_t packed_load_coordinate, openj7_table_read_corners_fn read_primary,
    void *primary_context, openj7_table_read_corners_fn read_secondary,
    void *secondary_context, uint16_t *weighted_sum);
uint16_t openj7_cycle_fill_apply_mode_gain(uint16_t weighted_sum,
    uint8_t mode_gate_set, uint8_t multiplier);
uint16_t openj7_cycle_fill_apply_correction_gain(uint16_t adjusted_sum,
    uint8_t correction_factor);
openj7_calibration_status openj7_cycle_fill_calculate_base(
    uint8_t packed_load_coordinate, uint8_t mode_gate_set,
    uint8_t multiplier, uint8_t correction_curve_index,
    uint8_t correction_curve_fraction,
    openj7_table_read_corners_fn read_primary, void *primary_context,
    openj7_table_read_corners_fn read_secondary, void *secondary_context,
    openj7_curve_read_neighbors_fn read_correction_curve,
    void *correction_curve_context, uint16_t *base_fill);
uint16_t openj7_cycle_fill_apply_runtime_scale(uint16_t base_fill,
    uint8_t control_flags, uint8_t state_slot_a, uint8_t state_slot_b,
    uint8_t state_slot_c_low, uint8_t state_slot_c_high);
uint8_t openj7_cycle_fill_blend_enrichment(uint8_t initial_value,
    uint8_t secondary_value, uint8_t primary_factor,
    uint8_t tertiary_value, uint8_t secondary_factor);

#endif
