#ifndef OPENJ7_FAN_H
#define OPENJ7_FAN_H

#include "common.h"

void Fan_Init(void);
void Fan_Calculate(uint8_t coolant_temperature_code);

extern OPENJ7_BIT g_fan_request;

#endif /* OPENJ7_FAN_H */
