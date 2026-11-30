#ifndef OPENJ7_PUMP_H
#define OPENJ7_PUMP_H

#include "common.h"

void Pump_Init(void);
void Pump_Calculate(uint16_t rpm);

#if defined(OPENJ7_TEST_PUMP)
uint8_t Pump_Smoke_Check(void);
#endif

extern OPENJ7_BIT g_pump_request;

#endif /* OPENJ7_PUMP_H */
