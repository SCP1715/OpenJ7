#ifndef OPENJ7_GTC_H
#define OPENJ7_GTC_H

#include "common.h"

void Gtc_Init(void);

/* RPM — Q4 как MOD00_VAR57; coolant — выход TWAT перед quantizer F87D. */
uint8_t Gtc_Update_Surface(uint8_t rpm_coordinate_q4,
    uint8_t coolant_temperature_code);

/* Отдельный путь GBC: возвращает сырое 16-битное значение CODE[0x6BC8]. */
uint16_t Gtc_Update_GBC_State(uint16_t gbc_value);
uint8_t Gtc_Update_Fuel_Air_Coolant_Correction(
    uint8_t rpm_coordinate_q4, uint8_t gbc_coordinate_q4,
    uint8_t throttle_coordinate_q4,
    uint8_t coolant_index, uint8_t air_temperature_index,
    uint8_t air_temperature_valid);
void Gtc_Update_Poststart_State(uint8_t start_active,
    uint8_t coolant_temperature_index);
void Gtc_Update_Film_Block_State(uint8_t coolant_temperature_index);
uint8_t Gtc_Film_Calculation_Blocked(void);
uint16_t Gtc_Update_Pressure_State(uint16_t current_pressure,
    uint8_t coolant_index, uint8_t rpm_runtime32,
    uint8_t pressure_coordinate, uint8_t pressure_mode);
uint16_t Gtc_Update_Throttle_Enrichment(uint8_t throttle_code,
    uint8_t base_gbc, uint8_t coolant_index, uint8_t rpm_1);
uint8_t Gtc_Update_Dynamic_Ignition_Correction(uint8_t rpm_runtime32,
    uint8_t coolant_code);
void Gtc_Update_Acceleration_Ignition_Retard(uint8_t rpm_runtime32,
    uint8_t speed_rpm_index, uint8_t speed_valid);
uint8_t Gtc_Update_Idle_Exit(uint8_t idle_active,
    uint8_t coolant_temperature_index);

extern OPENJ7_XDATA uint8_t g_gtc_surface_cycle;
extern OPENJ7_XDATA uint8_t g_gtc_surface_limit;
extern OPENJ7_XDATA uint8_t g_gtc_surface_secondary_q4;
extern OPENJ7_XDATA uint8_t g_gtc_surface_output_852f;
extern OPENJ7_XDATA uint8_t g_gtc_surface_output_736d;
extern OPENJ7_XDATA uint8_t g_gtc_surface_current_output;
extern OPENJ7_XDATA uint8_t g_gtc_gbc_coordinate;
extern OPENJ7_XDATA uint8_t g_gtc_gbc_delta;
extern OPENJ7_XDATA uint16_t g_gtc_gbc_table_value;
extern OPENJ7_XDATA uint8_t g_gtc_idle_exit_state;
extern OPENJ7_XDATA uint16_t g_gtc_idle_exit_addition;
extern OPENJ7_XDATA uint16_t g_gtc_pressure_addition;
extern OPENJ7_XDATA uint16_t g_gtc_pressure_previous;
extern OPENJ7_XDATA uint8_t g_gtc_ff4d_coordinate;
extern OPENJ7_XDATA uint8_t g_gtc_ff4f_value;
extern OPENJ7_XDATA uint8_t g_gtc_fuel_air_correction_q7;
extern OPENJ7_XDATA uint16_t g_gtc_throttle_enrichment;
extern OPENJ7_XDATA uint8_t g_gtc_dynamic_ignition_correction;
extern OPENJ7_XDATA uint8_t g_gtc_acceleration_ignition_retard;

#endif /* OPENJ7_GTC_H */
