#ifndef OPENJ7_CALIBRATION_RAM_GRID_H
#define OPENJ7_CALIBRATION_RAM_GRID_H

#include "openj7/calibration_grid.h"
#include "openj7/byte_interpolation.h"
#include "openj7/cycle_fill.h"
#include "openj7/table_lookup.h"
#include "openj7/calibration_ram.h"

/* Samples four active RAM cells under one calibration-bank critical section. */
openj7_calibration_status openj7_calibration_ram_grid_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    const openj7_grid_view *grid, uint16_t x, uint16_t y,
    int32_t raw_scale_q16, int32_t raw_offset_q16, int32_t *result_q16,
    uint16_t *generation);

/* Samples two active RAM curve points under one critical section. */
openj7_calibration_status openj7_calibration_ram_curve_sample(
    openj7_calibration_bank *bank, uint16_t map_id, const uint16_t *axis,
    size_t count, uint16_t input, int32_t raw_scale_q16,
    int32_t raw_offset_q16, int32_t *result_q16, uint16_t *generation);

/* Samples a captured map using packed coordinates in one RAM transaction. */
openj7_calibration_status openj7_calibration_ram_map16_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result,
    uint16_t *generation);
/* Reads both cycle-fill maps from active RAM; revisions are reported apart. */
openj7_calibration_status openj7_calibration_ram_cycle_fill_map_sum(
    openj7_calibration_bank *bank, uint16_t primary_map_id,
    uint16_t secondary_map_id, uint8_t packed_load_coordinate,
    uint16_t *weighted_sum,
    uint16_t *generation_76ef, uint16_t *generation_75ef);

typedef struct openj7_cycle_fill_request {
    uint16_t primary_map_id;
    uint16_t secondary_map_id;
    uint16_t correction_curve_id;
    uint8_t packed_load_coordinate;
    uint8_t mode_gate_set;
    uint8_t multiplier;
    uint8_t correction_curve_index;
    uint8_t correction_curve_fraction;
    uint8_t table_control_byte;
    uint8_t state_slot_a;
    uint8_t state_slot_b;
    uint8_t state_slot_c_low;
    uint8_t state_slot_c_high;
} openj7_cycle_fill_request;

typedef struct openj7_cycle_fill_result {
    uint16_t cycle_fill;
    uint16_t generation_76ef;
    uint16_t generation_75ef;
    uint16_t generation_curve;
} openj7_cycle_fill_result;

/* Computes the observed 0xE02F..0xE10D fill path from three captured maps. */
openj7_calibration_status openj7_calibration_ram_cycle_fill_calculate(
    openj7_calibration_bank *bank, const openj7_cycle_fill_request *request,
    openj7_cycle_fill_result *result);
openj7_calibration_status openj7_calibration_ram_map32_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result,
    uint16_t *generation);
openj7_calibration_status openj7_calibration_ram_map32x16_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_x, uint8_t packed_y, uint8_t *result,
    uint16_t *generation);

/* Applies the configured byte-pair rounding to two active RAM cells. */
openj7_calibration_status openj7_calibration_ram_byte_curve_sample(
    openj7_calibration_bank *bank, uint16_t map_id, uint8_t lower_index,
    uint8_t fraction, uint8_t *result, uint16_t *generation);

/* 32-point packed-index curve using the confirmed 0xAFE2 floor rounding. */
openj7_calibration_status openj7_calibration_ram_curve32_packed_sample(
    openj7_calibration_bank *bank, uint16_t map_id,
    uint8_t packed_input, uint8_t *result, uint16_t *generation);

/* Samples a curve with points spaced at five input units. */
openj7_calibration_status openj7_calibration_ram_curve_step5_sample(
    openj7_calibration_bank *bank, uint16_t map_id, size_t count,
    uint8_t input, uint8_t *result, uint16_t *generation);

#endif
