#ifndef OPENJ7_IGNITION_H
#define OPENJ7_IGNITION_H

#include "common.h"

void Ignition_Calculate(void);
#if defined(ROTARY_ENGINE)
extern OPENJ7_XDATA volatile uint8_t g_rotary_anchor[2];
void Ignition_Rotary_Reset(void);
void Ignition_Rotary_Capture(uint16_t capture, uint16_t interval, uint8_t rotor);
#else
void Ignition_Process_Crank_Edge(uint16_t capture, uint16_t interval,
    uint8_t position, uint8_t r7, uint8_t phase);
#if defined(OPENJ7_TEST_PHASE)
void Ignition_Scheduler_Reset(void);
#endif
extern OPENJ7_XDATA volatile uint16_t g_ignition_active_dwell_ticks;
#if defined(OPENJ7_TEST_PHASE)
void Ignition_Test_Build_Events(uint8_t raw_advance, uint8_t dwell_raw);
#endif
#endif
void Ignition_Set_Production_Inputs(uint8_t rpm_q4,
    uint8_t throttle_raw, uint8_t pressure_q4, uint8_t coolant_index);
void Ignition_Set_Start_Override(int8_t raw_advance, uint8_t active);
uint8_t Ignition_Runtime_Override_Apply(uint8_t operation,
    uint8_t raw_advance);
extern OPENJ7_XDATA uint8_t g_ignition_launch_retard;
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
/* Для изолированной проверки MOD00_FNDE9E; расчёт code_42E0 задаётся ниже. */
void Ignition_Set_Source_Inputs(uint8_t use_pressure, uint8_t mode,
    uint8_t rpm_q4, uint8_t throttle_raw, uint8_t pressure_q4,
    uint8_t direct_bit_5a, uint8_t state_6b, uint8_t correction_f802);
/* Индексы исходных кривых и gate Hardware.4 из code_42E0. */
void Ignition_Set_Temperature_Inputs(uint8_t coolant_index,
    uint8_t air_index, uint8_t air_correction_enabled);
#endif
/* Входы dwell-таблицы и конфигурационный выбор режима катушек 2111. */
void Ignition_Set_Dwell_Inputs(uint8_t rpm_q4, uint8_t voltage_q4,
    uint8_t paired_mode);
#if !defined(ROTARY_ENGINE)
extern OPENJ7_BIT volatile g_ignition_paired_mode;
#endif
extern OPENJ7_XDATA volatile uint16_t g_ignition_advance_ticks;
extern OPENJ7_XDATA volatile uint16_t g_ignition_dwell_ticks;
extern OPENJ7_XDATA volatile uint16_t g_ignition_deadline;
extern OPENJ7_XDATA volatile uint8_t g_ignition_raw_map_value;
extern OPENJ7_XDATA volatile uint8_t g_ignition_dwell_raw_value;
extern OPENJ7_XDATA volatile uint8_t g_ignition_correction_f802;
extern OPENJ7_XDATA volatile uint16_t g_ignition_input_rpm_raw;
#endif /* OPENJ7_IGNITION_H */
