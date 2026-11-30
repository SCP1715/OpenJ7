#include "openj7/calibration_grid.h"
#include "openj7/calibration_ram.h"
#include "openj7/calibration_ram_c509.h"
#include "openj7/calibration_ram_grid.h"
#include "openj7/ccu_compare_c509.h"
#include "openj7/crank_trigger.h"
#include "openj7/crank_n_plus_one.h"

/*
 * Link-and-call smoke test only. It does not model ECU peripherals, memory
 * layout, interrupt vectors, or engine-control behavior.
 */
static const uint16_t x_axis[2] = {0U, 10U};
static const uint16_t y_axis[2] = {0U, 10U};
static const uint8_t raw_values[4] = {0U, 10U, 20U, 30U};
static const uint8_t curve_values[2] = {0U, 20U};
static const uint8_t calibration_defaults[4] = {10U, 20U, 30U, 40U};
static const openj7_grid_view grid = {
    2U, 2U, x_axis, y_axis, raw_values
};
static uint8_t calibration_ram_pool[4];
static uint8_t calibration_readback[1];
static uint8_t calibration_patch[1] = {55U};
static uint16_t calibration_generation;
static openj7_calibration_map calibration_map;
static openj7_calibration_bank calibration_bank;
static const uint8_t c509_calibration_defaults[4] = {
    3U, 6U, 9U, 12U
};
static openj7_calibration_map c509_calibration_map = {
    2U, 4U, c509_calibration_defaults, 0UL, 0, 0, 0U, 0U, 0U
};
static openj7_calibration_bank c509_calibration_bank;
static uint8_t c509_calibration_patch = 42U;
static uint8_t c509_calibration_readback;
static uint16_t c509_calibration_generation;
static openj7_calibration_segment c509_calibration_segment;
static openj7_calibration_segment calibration_segment;
static openj7_crank_trigger crank_trigger;
static const openj7_crank_trigger_config crank_config = {60U, 2U, 384U};
static openj7_crank_n_plus_one crank_n_plus_one;
static openj7_crank_n_plus_one_config crank_n_plus_one_config;
static const uint8_t event_fractions[4] = {0x80U, 0x40U, 0x20U, 0x10U};
static const uint8_t event_indices[4] = {0x10U, 0x12U, 0x14U, 0x16U};
static openj7_ccu_event_plan event_plan;

volatile unsigned char openj7_grid_status;
volatile unsigned char openj7_curve_status;
volatile unsigned char openj7_smoke_passed;
volatile unsigned char openj7_ram_smoke_status;
volatile unsigned char openj7_ram_smoke_passed;
volatile unsigned char openj7_ram_grid_smoke_status;
volatile unsigned char openj7_ram_grid_smoke_passed;
volatile unsigned char openj7_ram_curve_smoke_passed;
volatile unsigned char openj7_c509_ram_smoke_status;
volatile unsigned char openj7_c509_ram_smoke_passed;
volatile unsigned char openj7_c509_ram_eal_disabled_preserved;
volatile unsigned char openj7_c509_ram_eal_enabled_preserved;
volatile unsigned char openj7_crank_trigger_smoke_passed;
volatile unsigned char openj7_crank_n_plus_one_smoke_passed;
volatile int32_t openj7_grid_result_q16;
volatile int32_t openj7_curve_result_q16;
volatile int32_t openj7_ram_grid_smoke_result_q16;

__sbit __at (0xAF) OPENJ7_TEST_EAL;

static uint8_t enter_critical(void *context) OPENJ7_REENTRANT
{
    (void)context;
    return 0U;
}

static void leave_critical(void *context, uint8_t previous_state)
    OPENJ7_REENTRANT
{
    (void)context;
    (void)previous_state;
}

void main(void)
{
    int32_t result_q16 = 0L;

    (void)openj7_ccu_event_plan_build(0x10U, event_indices,
        0U, 1U, 0U, 0U, 0x1000U, 0x1234U, event_fractions, &event_plan);
    (void)openj7_ccu_compare_c509_apply_plan(&event_plan);
    (void)openj7_ccu_event_plan_build(0x12U, event_indices,
        0U, 0U, 0U, 0U, 0x1000U, 0x1234U, event_fractions, &event_plan);
    (void)openj7_ccu_compare_c509_apply_plan(&event_plan);
    (void)openj7_ccu_event_plan_build(0x14U, event_indices,
        2U, 0U, 0U, 0U, 0x1000U, 0x1234U, event_fractions, &event_plan);
    (void)openj7_ccu_compare_c509_apply_plan(&event_plan);
    (void)openj7_ccu_event_plan_build(0x16U, event_indices,
        0U, 0U, 0U, 0U, 0x1000U, 0x1234U, event_fractions, &event_plan);
    (void)openj7_ccu_compare_c509_apply_plan(&event_plan);

    openj7_grid_status = (unsigned char)openj7_grid_sample(&grid, 5U, 5U,
        OPENJ7_Q16_ONE, 0L, &result_q16);
    openj7_grid_result_q16 = result_q16;
    openj7_curve_status = (unsigned char)openj7_curve_sample(x_axis,
        curve_values, 2U, 5U, OPENJ7_Q16_ONE, 0L, &result_q16);
    openj7_curve_result_q16 = result_q16;
    openj7_smoke_passed = (unsigned char)(
        openj7_grid_status == (unsigned char)OPENJ7_CALIBRATION_OK
        && openj7_curve_status == (unsigned char)OPENJ7_CALIBRATION_OK
        && openj7_grid_result_q16 == 15L * OPENJ7_Q16_ONE
        && openj7_curve_result_q16 == 10L * OPENJ7_Q16_ONE);

    calibration_map.id = 1U;
    calibration_map.size = 4U;
    calibration_map.nonvolatile_defaults = calibration_defaults;
    openj7_ram_smoke_status = (unsigned char)openj7_calibration_bank_init(
        &calibration_bank, &calibration_map, 1U, calibration_ram_pool,
        sizeof(calibration_ram_pool), enter_critical, leave_critical, 0);
    calibration_segment.offset = 1U;
    calibration_segment.length = 1U;
    calibration_segment.destination = calibration_readback;
    if (openj7_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK) {
        openj7_ram_smoke_status = (unsigned char)openj7_calibration_capture(
            &calibration_bank, calibration_map.id);
    }
    if (openj7_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK) {
        openj7_ram_smoke_status = (unsigned char)openj7_calibration_write(
            &calibration_bank, calibration_map.id, 1U, calibration_patch,
            1U, &calibration_generation);
    }
    if (openj7_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK) {
        openj7_ram_smoke_status = (unsigned char)openj7_calibration_readv(
            &calibration_bank, calibration_map.id, &calibration_segment, 1U,
            &calibration_generation);
    }
    openj7_ram_smoke_passed = (unsigned char)(
        openj7_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK
        && calibration_readback[0] == 55U
        && calibration_defaults[1] == 20U);
    openj7_ram_grid_smoke_status = (unsigned char)(
        openj7_calibration_ram_grid_sample(&calibration_bank,
            calibration_map.id, &grid, 5U, 5U, OPENJ7_Q16_ONE, 0L,
            &result_q16,
            &calibration_generation) == OPENJ7_CALIBRATION_OK);
    openj7_ram_grid_smoke_result_q16 = result_q16;
    openj7_ram_grid_smoke_passed = (unsigned char)(
        openj7_ram_grid_smoke_status != 0U
        && openj7_ram_grid_smoke_result_q16 == 135L * OPENJ7_Q16_ONE / 4L);
    openj7_ram_curve_smoke_passed = (unsigned char)(
        openj7_calibration_ram_curve_sample(&calibration_bank,
            calibration_map.id, x_axis, 2U, 5U, OPENJ7_Q16_ONE, 0L,
            &result_q16, &calibration_generation) == OPENJ7_CALIBRATION_OK
        && result_q16 == 65L * OPENJ7_Q16_ONE / 2L);

    OPENJ7_TEST_EAL = 0;
    openj7_c509_ram_smoke_status = (unsigned char)
        openj7_calibration_ram_c509_init(&c509_calibration_bank,
            &c509_calibration_map, 1U);
    if (openj7_c509_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK) {
        openj7_c509_ram_smoke_status = (unsigned char)
            openj7_calibration_capture(&c509_calibration_bank,
                c509_calibration_map.id);
    }
    openj7_c509_ram_eal_disabled_preserved =
        (unsigned char)(OPENJ7_TEST_EAL == 0U);
    OPENJ7_TEST_EAL = 1;
    if (openj7_c509_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK) {
        openj7_c509_ram_smoke_status = (unsigned char)
            openj7_calibration_write(&c509_calibration_bank,
                c509_calibration_map.id, 2U, &c509_calibration_patch,
                1U, &c509_calibration_generation);
    }
    c509_calibration_segment.offset = 2U;
    c509_calibration_segment.length = 1U;
    c509_calibration_segment.destination = &c509_calibration_readback;
    if (openj7_c509_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK) {
        openj7_c509_ram_smoke_status = (unsigned char)
            openj7_calibration_readv(&c509_calibration_bank,
                c509_calibration_map.id, &c509_calibration_segment, 1U,
                &c509_calibration_generation);
    }
    openj7_c509_ram_eal_enabled_preserved =
        (unsigned char)(OPENJ7_TEST_EAL != 0U);
    OPENJ7_TEST_EAL = 0;
    openj7_c509_ram_smoke_passed = (unsigned char)(
        openj7_c509_ram_smoke_status == (unsigned char)OPENJ7_CALIBRATION_OK
        && c509_calibration_readback == c509_calibration_patch
        && c509_calibration_defaults[2] == 9U
        && openj7_c509_ram_eal_disabled_preserved != 0U
        && openj7_c509_ram_eal_enabled_preserved != 0U);

    openj7_crank_trigger_smoke_passed = (unsigned char)(
        openj7_crank_trigger_init(&crank_trigger, &crank_config)
            == OPENJ7_CRANK_TRIGGER_NEED_BASELINE
        && openj7_crank_trigger_feed(&crank_trigger, 1000U)
            == OPENJ7_CRANK_TRIGGER_NEED_BASELINE
        && openj7_crank_trigger_feed(&crank_trigger, 1100U)
            == OPENJ7_CRANK_TRIGGER_NEED_BASELINE
        && openj7_crank_trigger_feed(&crank_trigger, 1200U)
            == OPENJ7_CRANK_TRIGGER_UNSYNCED);
    openj7_crank_n_plus_one_smoke_passed = (unsigned char)(
        openj7_crank_n_plus_one_configure(36U, &crank_n_plus_one_config)
            == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED
        && openj7_crank_n_plus_one_init(&crank_n_plus_one,
            &crank_n_plus_one_config)
            == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE
        && openj7_crank_n_plus_one_feed(&crank_n_plus_one, 1000U)
            == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE
        && openj7_crank_n_plus_one_feed(&crank_n_plus_one, 1100U)
            == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    for (;;) {
        /* Inspect status/results in the linker map or simulator if desired. */
    }
}
