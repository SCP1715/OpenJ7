#ifndef OPENJ7_KNOCK_H
#define OPENJ7_KNOCK_H

#include "common.h"

#define OPENJ7_KNOCK_CHANNEL_COUNT 4u

void Knock_Init(void);
void Knock_Reset_Learning(void);
extern OPENJ7_XDATA uint8_t g_knock_learning_table[48];
#if defined(OPENJ7_ENABLE_TEST_API)
void Knock_Load_Learning_Value(uint8_t index, uint8_t value);
uint8_t Knock_Get_Learning_Value(uint8_t index);
#endif
extern OPENJ7_BIT volatile g_knock_learning_dirty;
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* Встроенный сброс исключает отдельный вызов через кодовый трамплин. */
#define Knock_Clear_Learning_Dirty() (g_knock_learning_dirty = 0u)
#else
void Knock_Clear_Learning_Dirty(void);
#endif

/* Вызывать из квалифицированного producer-а события/границы цикла. */
#if defined(OPENJ7_ENABLE_TEST_API)
void Knock_Set_Rpm_Index(uint8_t rpm_index);
#endif
void Knock_Set_Runtime_State(uint16_t rpm, uint8_t rpm_runtime,
    uint8_t rpm_runtime32, uint8_t gbc_coordinate,
    uint8_t pressure_mode);
void Knock_Set_Sensor_Level(uint8_t raw_level, uint8_t valid);
#if defined(OPENJ7_ENABLE_TEST_API)
void Knock_Notify_Event(uint8_t channel_mask);
#endif
void Knock_Request_Cycle_Update(void);
void Knock_Process(void);
void Knock_Update_Sensor_Diagnostic(uint8_t maf_fault);
extern OPENJ7_XDATA uint8_t g_knock_sensor_error;
uint8_t Knock_Get_Retard(uint8_t channel);
uint8_t Knock_Update_Ignition_State(void);
extern OPENJ7_XDATA volatile uint8_t g_state_2b5;
extern OPENJ7_BIT g_knock_noise_low_error;
extern OPENJ7_BIT g_knock_noise_high_error;
#if defined(OPENJ7_TEST_DTC_MASK)
void Knock_Test_Set_Noise_Diagnostic_Flags(uint8_t flags);
void Knock_Test_Set_Diagnostic_Noise(uint8_t channel, uint16_t noise);
#endif

extern OPENJ7_XDATA volatile uint8_t g_knock_event_mask;
/* Письменный mailbox producer-а; Knock_Process атомарно забирает его. */
extern OPENJ7_XDATA volatile uint8_t g_knock_event;
extern OPENJ7_XDATA volatile uint8_t
    g_knock_retard[OPENJ7_KNOCK_CHANNEL_COUNT];
extern OPENJ7_XDATA volatile uint16_t g_knock_noise_accumulator;
extern OPENJ7_XDATA volatile uint8_t g_knock_rpm_1;
extern OPENJ7_XDATA volatile uint8_t g_knock_zone_number;

#endif /* OPENJ7_KNOCK_H */
