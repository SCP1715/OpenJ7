#include "openj7/c509_runtime_startup.h"

#include "openj7/calibration_ram_c509.h"
#include "openj7/int6_vector_c509.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) OPENJ7_STARTUP_EAL;
#else
#error "c509_runtime_startup requires Keil C51 or SDCC MCS-51"
#endif

static void disable_global_interrupts(void)
{
#if defined(__C51__)
    EAL = 0;
#else
    OPENJ7_STARTUP_EAL = 0;
#endif
}

openj7_c509_runtime_startup_status openj7_c509_runtime_startup(
    const openj7_c509_runtime_config *config,
    openj7_calibration_status *calibration_status)
{
    openj7_calibration_status status;

    disable_global_interrupts();
    if (calibration_status != 0) {
        *calibration_status = OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (config == 0 || config->calibration_bank == 0
        || config->calibration_maps == 0
        || config->calibration_map_count == 0U
        || config->startup_map_ids == 0U
        || config->startup_map_count == 0U
        || config->initial_int6_state == 0
        || config->knock_adc_poll_budget == 0U
        || config->hardware_5 > 1U
        || config->capture_window_limit == 0U) {
        return OPENJ7_C509_RUNTIME_INVALID_CONFIG;
    }

    status = openj7_calibration_ram_c509_init(config->calibration_bank,
        config->calibration_maps, config->calibration_map_count);
    if (status != OPENJ7_CALIBRATION_OK) {
        if (calibration_status != 0) {
            *calibration_status = status;
        }
        return OPENJ7_C509_RUNTIME_CALIBRATION_INIT_FAILED;
    }

    status = openj7_calibration_capture_many(config->calibration_bank,
        config->startup_map_ids, config->startup_map_count);
    if (calibration_status != 0) {
        *calibration_status = status;
    }
    if (status != OPENJ7_CALIBRATION_OK) {
        return OPENJ7_C509_RUNTIME_CALIBRATION_CAPTURE_FAILED;
    }

    if (openj7_int6_vector_initialize_c509(config->initial_int6_state,
            config->knock_adc_poll_budget, config->hardware_5,
            config->capture_window_limit) == 0U) {
        return OPENJ7_C509_RUNTIME_INT6_INIT_FAILED;
    }

    /* The vector initializer restores the already-disabled EAL state. */
    disable_global_interrupts();
    return OPENJ7_C509_RUNTIME_READY;
}
