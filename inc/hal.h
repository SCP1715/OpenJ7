#ifndef OPENJ7_HAL_H
#define OPENJ7_HAL_H

#include "common.h"

void HAL_Init(void);
void HAL_Interrupts_Enable(void);
uint8_t HAL_Interrupts_Save(void);
void HAL_Interrupts_Restore(uint8_t state);
void HAL_Crank_Signal_Lost(void);
void HAL_Crank_Signal_Restored(void);
void HAL_Prepare_XRAM_Boot_Handoff(void);
void HAL_Quiesce_Engine_For_Service(void);
/* -1 означает ошибку выборки, занятой АЦП или таймаут. */
#if !defined(OPENJ7_FIXED_LAYOUT) || defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_TEST_OLT) || defined(OPENJ7_TEST_EEPROM) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_DEBUG)
int16_t HAL_ADC_Read(uint8_t channel);
#endif
int16_t HAL_ADC_Read_Request(uint8_t request);
/* Читать только из основного цикла: Timer1 ISR использует signed API. */
uint8_t HAL_ADC_Read_Byte(uint8_t channel);
extern OPENJ7_BIT g_hal_adc_foreground_byte_valid;
extern OPENJ7_BIT volatile g_hal_adc_busy;
#if defined(OPENJ7_GENERIC_PIN_API)
void HAL_Set_Pin(uint8_t port, uint8_t pin, uint8_t state);
#endif
#if defined(OPENJ7_GENERIC_PIN_API) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
uint8_t HAL_Get_Pin(uint8_t port, uint8_t pin);
#endif
#if defined(OPENJ7_GENERIC_PIN_API)
void HAL_DA10_Set_Output(uint8_t output, uint8_t active);
#endif
void HAL_DA10_Set_LowBank_Mask(uint8_t mask, uint8_t active);
void HAL_DA10_Set_HighBank_Mask(uint8_t mask, uint8_t active);
void HAL_DA10_Stop_Engine_Outputs(void);
void HAL_DA10_Apply_Engine_Stop_Output_State(void);
void HAL_DA10_Read_Diagnostics(void);
uint8_t HAL_Idle_Stepper_Fault_Inputs(void);
#if defined(OPENJ7_FIXED_LAYOUT)
extern volatile uint8_t g_hal_idle_stepper_diagnostic_pending;
#define HAL_Idle_Stepper_Take_Diagnostic_Pending() \
    (g_hal_idle_stepper_diagnostic_pending != 0u \
        ? (g_hal_idle_stepper_diagnostic_pending = 0u, 1u) : 0u)
#else
uint8_t HAL_Idle_Stepper_Take_Diagnostic_Pending(void);
#endif
void HAL_Idle_Stepper_Set_Enabled(uint8_t enabled);
void HAL_Idle_Stepper_Advance(uint8_t phase_offset);
void HAL_Timer_Start(void);
void HAL_Boost_PWM_Set(uint8_t duty_percent, uint8_t enabled);
void HAL_DA10_Set_P52_PWM_Ticks(uint8_t threshold_ticks, uint8_t enabled);
void HAL_Request_Async_Injection(uint8_t compare_channel_mask,
    uint16_t pulse_ticks);
uint8_t HAL_Take_20ms_Tick(void);
void HAL_Main_Cycle_Complete(void);
#if defined(OPENJ7_TEST_DTC_MASK)
void HAL_Test_Set_20ms_Pending(uint8_t pending);
void HAL_Test_Set_Reset_State(uint8_t cause, uint8_t marker);
#endif
#if defined(__SDCC)
void HAL_Timer1_ISR(void) __interrupt (3);
#if !defined(ROTARY_ENGINE)
void HAL_CCU_Compare_ISR(void) __interrupt (18);
#endif
#elif defined(__C51__)
void HAL_Timer1_ISR(void) interrupt 3;
#if !defined(ROTARY_ENGINE)
void HAL_CCU_Compare_ISR(void) interrupt 18;
#endif
#endif
uint16_t HAL_Timer2_Get(void);
void HAL_Compare_Init(void);
void HAL_Ignition_Arm_Compare(uint8_t channel_mask, uint16_t compare,
    uint8_t output_level);
void HAL_Ignition_Set_Compare_Interrupt(uint8_t enabled);
void HAL_DRT_Output_Pulse(uint8_t accumulator_high);
#if defined(ROTARY_ENGINE)
/* Каналы 0–3 — форсунки, 4–7 — катушки. */
void HAL_Rotary_Schedule_Pulse(uint8_t channel, uint16_t end, uint16_t ticks);
#else
void HAL_Schedule_Events(void);
#endif
void HAL_Compare_Service(void);
void HAL_Watchdog_Request_Reset(void);
void HAL_Watchdog_Request_Clean_Reset(void);
void HAL_Watchdog_Feed(void);
extern OPENJ7_XDATA volatile uint8_t g_hal_saved_lambda_threshold_mode;
void HAL_Powerdown_Store_Checksum(uint8_t run_seconds);
void HAL_Powerdown_Delay_Sample_Interval(void);
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* Fixed-layout встраивает эти три записи и убирает отдельный CALL/RET. */
__sfr __at (0xC1) HAL_CCEN;
__sfr __at (0xC9) HAL_CC4EN;
__sfr __at (0xB1) HAL_SYSCON;
#define HAL_Powerdown_Begin_Final_Wait() \
    do { \
        HAL_CCEN = 0u; \
        HAL_CC4EN = 0u; \
        HAL_SYSCON = 0u; \
    } while (0)
#else
void HAL_Powerdown_Begin_Final_Wait(void);
#endif
void HAL_Powerdown_Abort_To_Run(void);
void HAL_Powerdown_Enter_Final(void);

extern OPENJ7_XDATA volatile uint8_t g_da10_diagnostic_status[4];
extern volatile OPENJ7_XDATA uint8_t g_hal_timer1_overrun;
extern OPENJ7_XDATA uint8_t g_hal_main_cycle_overrun;
/* Остаток выдержки 1612, в секундах; любой ненулевой остаток означает отказ. */
extern OPENJ7_XDATA uint8_t g_hal_processor_reset;

/* Отдельные дедлайны стендовых каналов; фаза пока общая, хранение раздельное. */
extern OPENJ7_XDATA volatile uint16_t g_injector_compare_deadlines[4];
extern OPENJ7_XDATA volatile uint16_t g_ignition_compare_deadlines[4];
void HAL_Clear_Engine_Compare_Deadlines(void);

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
void HAL_Smoke_Advance_Timer2(uint16_t ticks);
uint8_t HAL_Smoke_Injector_Active(void);
uint8_t HAL_Smoke_Coil_Active(void);
uint8_t HAL_Smoke_Coil_Active_Mask(void);
#endif
#if defined(OPENJ7_TEST_PHASE)
uint16_t HAL_Smoke_Read_Compare(uint8_t channel);
uint8_t HAL_Smoke_Compare_Enabled_Mask(void);
uint8_t HAL_Smoke_Coil_Pin_Mask(void);
void HAL_Smoke_Trigger_CCU_Compare(uint8_t channel_mask);
#endif

#endif /* OPENJ7_HAL_H */
