#ifndef OPENJ7_LAMBDA_H
#define OPENJ7_LAMBDA_H

#include "common.h"

/* Задание для одного нового измерения широкополосного канала. */
void Lambda_Set_Inputs(uint8_t rpm_q4, uint8_t throttle_q4,
    uint8_t pressure_q4, uint8_t use_pressure, uint8_t measured_raw,
    uint8_t enabled, uint8_t sample_ready);
void Lambda_Init(void);
void Lambda_Set_Learning_Enabled(uint8_t enabled);
/* Сохраняет таблицу обучения через транзакционный формат OpenJ7 EEPROM. */
uint8_t Lambda_Save_Learning(void);
void Lambda_Reset_Learning(void);
void Lambda_Set_Idle_Context(uint8_t idle_active,
    uint8_t coolant_index);
void Lambda_Notify_20ms_Tick(uint8_t heater_active);
uint8_t Lambda_Startup_Lamp_Is_Active(void);
void Lambda_Calculate(void);
#if defined(OPENJ7_TEST_BENCH)
int8_t Lambda_Get_Correction(void);
#endif
uint8_t Lambda_Apply_Fuel_Correction(uint8_t base_value);

extern OPENJ7_XDATA uint8_t g_lambda_target_raw;
extern OPENJ7_XDATA uint8_t g_lambda_measured_raw;
extern OPENJ7_XDATA int8_t g_lambda_correction;
extern OPENJ7_XDATA int8_t g_lambda_learning_table[256];
extern OPENJ7_XDATA uint8_t g_lambda_learning_dirty;

#endif /* OPENJ7_LAMBDA_H */
