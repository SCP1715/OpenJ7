#ifndef OPENJ7_CUTOFF_H
#define OPENJ7_CUTOFF_H

#include "common.h"

extern OPENJ7_BIT volatile g_fuel_cut_active;
extern OPENJ7_BIT volatile g_overrev_cut_active;
extern OPENJ7_BIT volatile g_overheat_cut_active;
extern OPENJ7_BIT volatile g_decel_cut_active;
extern OPENJ7_XDATA volatile uint8_t g_decel_cut_stage;

void Cutoff_Calculate(void);
void Cutoff_Update_Overrev(void);
void Cutoff_Notify_Idle_Exit(uint16_t rpm);
void Cutoff_Init(void);
void Cutoff_Notify_20ms_Tick(void);
void Cutoff_DSA_20ms_Tick(void);
#if defined(OPENJ7_TEST_CUTOFF)
uint8_t Cutoff_DSA_Smoke_Check(void);
#endif
void Launch_Update(uint16_t f94a_rpm, uint8_t speed_raw,
    uint8_t tick_20ms);
uint8_t Cutoff_Is_Cylinder_Cut(uint8_t cylinder, uint8_t slot);
uint8_t Cutoff_Requires_Global_Injector_Cut(void);
uint8_t Cutoff_Get_Decel_Ignition_Advance(uint16_t rpm,
    uint8_t OPENJ7_IDATA *raw_advance);
extern OPENJ7_BIT volatile g_launch_active;
extern OPENJ7_XDATA volatile uint8_t g_launch_ignition_retard;
extern OPENJ7_XDATA volatile uint8_t g_launch_rpm_limit;
extern OPENJ7_XDATA volatile uint8_t g_dsa_diag_state;

#endif /* OPENJ7_CUTOFF_H */
