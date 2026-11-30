#include "openj7/c509_code_read.h"
#include "openj7/c509_runtime_startup.h"

static xdata openj7_int6_event_runtime_input initial_input;
static xdata openj7_calibration_bank calibration_bank;
static xdata openj7_calibration_map calibration_maps[1];
static xdata openj7_c509_runtime_config runtime_config;
static xdata uint16_t startup_map_ids[1];
static xdata openj7_calibration_status calibration_status;
static xdata openj7_c509_runtime_startup_status startup_status;

void main(void)
{
    calibration_maps[0].id = 1U;
    calibration_maps[0].size = 1U;
    calibration_maps[0].nonvolatile_defaults = 0;
    calibration_maps[0].nonvolatile_address = 0x613CU;
    calibration_maps[0].read_nonvolatile = openj7_c509_code_read_source;
    calibration_maps[0].read_context = 0;
    startup_map_ids[0] = 1U;

    initial_input.phase_entry.current_compare = 100U;
    initial_input.phase_entry.previous_compare = 0U;
    initial_input.phase_entry.phase = 0U;
    initial_input.phase_entry.phase_gate_active = 1U;
    initial_input.interval = 100U;
    initial_input.event_slot = 7U;
    initial_input.event_indices[0] = 0xFFU;
    initial_input.event_indices[1] = 0xFFU;
    initial_input.event_indices[2] = 0xFFU;
    initial_input.event_indices[3] = 0xFFU;
    initial_input.output_mode = 3U;
    initial_input.flag_68 = 1U;
    initial_input.base_count = 0x1000U;
    initial_input.event_interval = 0x0200U;

    runtime_config.calibration_bank = &calibration_bank;
    runtime_config.calibration_maps = calibration_maps;
    runtime_config.calibration_map_count = 1U;
    runtime_config.startup_map_ids = startup_map_ids;
    runtime_config.startup_map_count = 1U;
    runtime_config.initial_int6_state = &initial_input;
    runtime_config.knock_adc_poll_budget = 0x0100U;
    runtime_config.hardware_5 = 0U;
    runtime_config.capture_window_limit = 1U;
    startup_status = openj7_c509_runtime_startup(&runtime_config,
        &calibration_status);
}
