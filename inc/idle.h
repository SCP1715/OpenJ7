#ifndef OPENJ7_IDLE_H
#define OPENJ7_IDLE_H

#include "common.h"

void Idle_Calculate(void);
/* Состояние диагностического запрета ADAPT_SSM, аналог DEV_FLAGS.5. */
extern OPENJ7_XDATA uint8_t g_idle_adaptation_override;
extern OPENJ7_XDATA uint8_t g_idle_control_fault;
#if defined(OPENJ7_TEST_DTC_MASK)
void Idle_Test_Diagnostic_Step(uint8_t regulated, uint8_t coolant_code,
    uint8_t coolant_index);
#endif
#define Process_Idle() Idle_Calculate()
#define Idle_Control() Idle_Calculate()
void Idle_Init(void);
#if (defined(OPENJ7_ENABLE_TEST_API) && !defined(OPENJ7_TEST_STACK_GUARD)) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
void Idle_Set_AC_Active(uint8_t active);
#endif
void Idle_Update_AC_Controller(uint8_t throttle_code,
    uint8_t coolant_code, uint8_t voltage_code, uint8_t speed_code);
extern OPENJ7_XDATA uint8_t g_idle_voltage_coordinate;
void Idle_Notify_20ms_Tick(uint8_t engine_running);
void Idle_Begin_Engine_Stop_Synchronization(void);
void Idle_Cancel_Engine_Stop_Synchronization(void);
void Idle_Service_Engine_Stop_Synchronization(uint8_t coolant_twat_index);
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
extern OPENJ7_XDATA int16_t g_idle_integral_error;
#define Idle_Get_Integral_Error() (g_idle_integral_error)
#else
int16_t Idle_Get_Integral_Error(void);
#endif
void Idle_Set_Mode_Active(uint8_t active);
extern OPENJ7_BIT volatile g_idle_ac_active;
void Idle_Apply_Fan_Step_Offset(uint8_t offset);

extern volatile uint8_t g_idle_steps;
extern OPENJ7_XDATA volatile uint8_t g_idle_target_rpm_raw;
extern OPENJ7_BIT volatile g_idle_mode_active;
extern volatile uint8_t g_idle_psm;
extern OPENJ7_XDATA volatile uint8_t g_idle_etm_open_ratio;
extern OPENJ7_XDATA volatile uint8_t g_idle_etm_command;

#endif /* OPENJ7_IDLE_H */
