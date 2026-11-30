#ifndef OPENJ7_BOOST_H
#define OPENJ7_BOOST_H

#include "common.h"

void Boost_Init(void);
void Boost_Set_Inputs(uint16_t rpm, uint8_t rpm_q4,
    uint8_t throttle_raw, uint8_t pressure_raw, uint8_t air_temp_raw,
    uint8_t air_temp_valid, uint8_t gear_index);
void Boost_Calculate(void);

extern OPENJ7_XDATA volatile uint8_t g_wgdc_duty;
extern OPENJ7_XDATA volatile uint8_t g_boost_target_raw;
#if defined(OPENJ7_DEBUG)
extern OPENJ7_XDATA volatile int16_t g_boost_error_raw;
#endif

#endif /* OPENJ7_BOOST_H */
