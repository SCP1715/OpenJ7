#ifndef OPENJ7_FUEL_H
#define OPENJ7_FUEL_H

#include "common.h"

#if defined(ROTARY_ENGINE)
void Fuel_Rotary_Capture(uint16_t tooth_period, uint8_t slot);
void Fuel_Rotary_Stop(void);
#endif

void Fuel_Init(void);
void Fuel_Update_Injection_Phase(uint16_t f94a_rpm);
void Fuel_Calculate(void);
void Fuel_Publish_Combined_Fill(uint16_t value);
void Fuel_Set_Start_Request(uint8_t request);
#if defined(OPENJ7_TEST_PHASE)
void Fuel_Test_Calculate_Injector_Pulse(void);
#endif
extern OPENJ7_XDATA uint8_t g_fuel_warmup_factor_q7;
extern OPENJ7_XDATA uint8_t g_fuel_warmup_correction_active;

/* Вход на границе CALC_INJ_STAT: пара P после подготовки IE0_0,
 * но до коэффициента CODE[0x5F24]. Это не сырой выход MOD05. */
typedef struct {
    uint16_t request_before_static_scale;
    uint8_t rpm_q4;
    uint8_t gbc_q4;
    uint8_t voltage_q4;
    uint8_t paired_mode;
    uint8_t injector_disabled;
} Fuel_Injection_Inputs;

/* Общий production-буфер исключает копию структуры в main.c. */
extern OPENJ7_XDATA volatile Fuel_Injection_Inputs injector_inputs;
extern OPENJ7_BIT volatile g_fuel_inputs_valid;
extern OPENJ7_BIT volatile g_injector_inputs_valid;

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG) \
    || (!defined(__SDCC) && !defined(__C51__))
void Fuel_Set_Injection_Inputs(
    const volatile OPENJ7_XDATA Fuel_Injection_Inputs *inputs);
#endif

typedef struct {
    uint8_t options_5f02;
    uint8_t runtime_speed_q4;
    uint8_t rpm;
    uint8_t psm_q4;
    uint8_t pressure_base_low;
    uint8_t pressure_base_high;
    uint8_t pressure_base_is_scaled;
    uint8_t throttle_raw;
    uint8_t pressure_coordinate;
    uint8_t rpm_runtime32;
    uint8_t air_temp_current;
    uint8_t air_temp_target;
    uint8_t air_temp_previous_filter;
    uint8_t air_temperature_index;
    uint8_t air_temperature_valid;
    uint8_t coolant_curve_index;
    uint8_t coolant_curve_fraction;
    uint8_t coolant_temperature_code;
    uint8_t previous_fill_low;
    uint8_t previous_fill_high;
    uint8_t temp_filter_q8;
    uint8_t normal_fill_filter_q8;
    uint8_t idle_fill_filter_q8;
    uint8_t idle_filter_selected;
    uint16_t crank_interval;
    uint8_t capture_mode;
    uint8_t maf_fallback_fill_valid;
    uint8_t maf_fallback_fill_low;
    uint8_t maf_fallback_fill_high;
} Fuel_Source_Inputs;

/* Общий production-буфер исключает копию структуры в main.c. */
extern OPENJ7_XDATA volatile Fuel_Source_Inputs fuel_inputs;

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG) \
    || (!defined(__SDCC) && !defined(__C51__))
void Fuel_Set_Source_Inputs(
    const volatile OPENJ7_XDATA Fuel_Source_Inputs *inputs);
#endif
extern OPENJ7_XDATA volatile uint16_t g_injector_pulse_ticks;
extern OPENJ7_XDATA volatile uint16_t g_injector_deadline;
extern OPENJ7_XDATA volatile uint16_t g_injector_final_value;
extern OPENJ7_XDATA volatile uint16_t g_injector_static_scaled_value;
extern OPENJ7_XDATA volatile uint16_t g_fuel_combined_fill;
extern OPENJ7_XDATA uint16_t g_fuel_filtered_fill;
extern OPENJ7_XDATA uint16_t g_fuel_derived_fill;
#if defined(OPENJ7_TEST_PHASE)
extern OPENJ7_XDATA uint16_t g_fuel_test_base_request;
extern OPENJ7_XDATA uint16_t g_fuel_test_request;
extern OPENJ7_XDATA uint8_t g_fuel_test_paired_mode;
extern OPENJ7_XDATA uint8_t g_fuel_test_rpm_q4;
extern OPENJ7_XDATA uint8_t g_fuel_test_gbc_q4;
#endif
extern OPENJ7_XDATA volatile uint16_t g_fuel_hsp_additional_raw;
extern uint8_t g_fuel_output_byte;
extern OPENJ7_XDATA uint8_t g_fuel_temperature_state;
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_DEBUG)
extern OPENJ7_XDATA volatile uint8_t g_injector_voltage_addition;
extern OPENJ7_XDATA volatile uint8_t g_injector_a071_value;
extern OPENJ7_XDATA uint16_t g_fuel_raw_load_value;
extern OPENJ7_XDATA uint8_t g_fuel_throttle_factor;
extern OPENJ7_XDATA uint8_t g_fuel_pressure_factor;
extern OPENJ7_XDATA uint8_t g_fuel_temperature_factor;
extern OPENJ7_XDATA uint8_t g_fuel_temperature_fraction;
extern OPENJ7_XDATA uint8_t g_fuel_calculation_valid;
extern OPENJ7_XDATA volatile uint8_t g_injection_phase_base;
extern OPENJ7_XDATA volatile uint8_t g_injection_phase_target;
#endif

#endif /* OPENJ7_FUEL_H */
