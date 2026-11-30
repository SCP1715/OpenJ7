#ifndef OPENJ7_HEATER_H
#define OPENJ7_HEATER_H

#include "common.h"

void Heater_Init(void);
void Heater_Set_Inputs(uint8_t enabled, uint8_t diagnostic_inhibit,
    uint8_t voltage_code, uint8_t coolant_code, uint8_t egt_guard_enabled,
    uint8_t egt_code, uint8_t cyclic_mode, uint8_t voltage_coordinate_q4);
void Heater_Process(void);

/* Логический запрос, опубликованный на DA10 OUT13 профиля R11/124. */
extern OPENJ7_BIT g_heater_output_request;

#endif /* OPENJ7_HEATER_H */
