#ifndef OPENJ7_PURGE_H
#define OPENJ7_PURGE_H

#include "common.h"

void Purge_Init(void);
void Purge_Calculate(uint8_t tick_20ms);

extern OPENJ7_XDATA uint8_t g_purge_request;
extern OPENJ7_XDATA uint8_t g_purge_duty;

#endif /* OPENJ7_PURGE_H */
