#ifndef OPENJ7_C509_RUNTIME_STARTUP_H
#define OPENJ7_C509_RUNTIME_STARTUP_H

#include "openj7/calibration_ram.h"
#include "openj7/int6_runtime_context.h"

typedef struct openj7_c509_runtime_config {
    openj7_calibration_bank *calibration_bank;
    openj7_calibration_map *calibration_maps;
    uint8_t calibration_map_count;
    const uint16_t *startup_map_ids;
    uint8_t startup_map_count;
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input)
        initial_int6_state;
    uint16_t knock_adc_poll_budget;
    uint8_t hardware_5;
    uint8_t capture_window_limit;
} openj7_c509_runtime_config;

typedef enum openj7_c509_runtime_startup_status {
    OPENJ7_C509_RUNTIME_READY = 0,
    OPENJ7_C509_RUNTIME_INVALID_CONFIG,
    OPENJ7_C509_RUNTIME_CALIBRATION_INIT_FAILED,
    OPENJ7_C509_RUNTIME_CALIBRATION_CAPTURE_FAILED,
    OPENJ7_C509_RUNTIME_INT6_INIT_FAILED
} openj7_c509_runtime_startup_status;

/*
 * Initializes the on-chip calibration pool and INT6 runtime with global
 * interrupts held disabled. Output scheduling remains disarmed; board-specific
 * safe-output setup and final interrupt arming must be performed separately.
 */
openj7_c509_runtime_startup_status openj7_c509_runtime_startup(
    const openj7_c509_runtime_config *config,
    openj7_calibration_status *calibration_status);

#endif
