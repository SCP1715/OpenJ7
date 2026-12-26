#ifndef OPENJ7_START_H
#define OPENJ7_START_H

#include "common.h"

typedef enum {
    OPENJ7_START_OFF = 0u,
    OPENJ7_START_CRANKING = 1u,
    OPENJ7_START_RUN = 2u,
    OPENJ7_START_WARMUP = 3u,
    OPENJ7_START_NORMAL = 4u
} OpenJ7_Start_State;

void Start_Init(void);
void Start_Set_Inputs(uint16_t rpm,
    uint8_t coolant_index, uint8_t rpm_index, uint8_t coolant_code);
extern OPENJ7_XDATA volatile uint8_t g_start_throttle_raw;
extern OPENJ7_XDATA uint8_t g_start_run_elapsed_seconds;
extern OPENJ7_XDATA volatile uint16_t g_start_starter_on_ticks;
extern OPENJ7_XDATA volatile uint8_t g_start_rpm_dwell_ticks;
extern OPENJ7_XDATA volatile uint8_t g_state_2a3;
void Start_Update_Starter_State(uint16_t rpm, uint8_t tick_20ms);
void Start_Notify_Crank_Event(void);
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* Счётчик уже обновляется в автомате стартера; чтение не требует обёртки. */
#define Start_Crank_DPKV_Qualified() (g_start_starter_on_ticks >= 50u)
#else
uint8_t Start_Crank_DPKV_Qualified(void);
#endif
void Start_Calculate(void);
uint8_t Start_Get_Poststart_Fuel_Addition(uint8_t gbc_coordinate);
OPENJ7_BIT Start_Is_Active(void);
OPENJ7_BIT Start_Is_Cranking(void);
OPENJ7_BIT Start_Is_Idle_Override(void);
OPENJ7_BIT Start_Uses_Warmup_Correction(void);
uint8_t Start_Get_Warmup_Correction_Q7(void);
uint8_t Start_Get_Coolant_Fallback_Index(void);
#define Start_Is_DRT_Warmup_Expired() (g_start_drt_warmup_expired)
void Start_Apply_Idle_Position(uint8_t normal_steps);

extern OPENJ7_BIT volatile g_start_starter_active;
extern OPENJ7_XDATA volatile uint8_t g_start_fuel_request;
extern OPENJ7_XDATA volatile uint8_t g_start_idle_position;
extern OPENJ7_XDATA volatile int8_t g_start_ignition_raw;
extern OPENJ7_BIT volatile g_start_drt_warmup_expired;
extern OpenJ7_Start_State start_state;
#define Start_Get_State() (start_state)

#endif /* OPENJ7_START_H */
