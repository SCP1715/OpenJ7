#ifndef OPENJ7_DIAGNOSTICS_H
#define OPENJ7_DIAGNOSTICS_H

#include "common.h"

typedef struct {
    uint16_t code;
    uint8_t status;
    uint8_t age;
} OpenJ7_DTC_Entry;

/* 64 исходных бита CTP плюс пять независимых fail-safe кодов OpenJ7. */
#define OPENJ7_DTC_CAPACITY 69u
#define OPENJ7_DTC_STATUS_INACTIVE 0u
#define OPENJ7_DTC_STATUS_ACTIVE 1u
#define OPENJ7_DTC_STATUS_STORED 2u
#define OPENJ7_DTC_SLOT_MAP 0u
#define OPENJ7_DTC_SLOT_COOLANT 3u
#define OPENJ7_DTC_CAM_SENSOR 0x0340u
#define OPENJ7_DTC_MAP_SENSOR 0x0105u
#define OPENJ7_DTC_OXYGEN_LOW 0x0131u
#define OPENJ7_DTC_OXYGEN_HIGH 0x0132u
#define OPENJ7_DTC_THROTTLE_SENSOR 0x0120u
#define OPENJ7_DTC_MAF_SENSOR 0x0100u
#define OPENJ7_DTC_AIR_TEMP_SENSOR 0x0110u
#define OPENJ7_DTC_COOLANT_SENSOR 0x0115u
#define OPENJ7_DTC_RAM_ERROR 0x0603u
#define OPENJ7_DTC_OXYGEN_HEATER 0x0135u
#define OPENJ7_DTC_SYSTEM_VOLTAGE_LOW 0x0562u
#define OPENJ7_DTC_SYSTEM_VOLTAGE_HIGH 0x0563u
#define OPENJ7_DTC_IDLE_ACTUATOR 0x1514u
#define OPENJ7_DTC_FUEL_PUMP_OPEN 0x1501u
#define OPENJ7_DTC_FUEL_PUMP_SHORT 0x1502u
#define OPENJ7_DTC_FUEL_PUMP_CONTROL 0x1541u
#define OPENJ7_DTC_FAN_RELAY 0x0480u
#define OPENJ7_DTC_THROTTLE_LOW 0x0122u
#define OPENJ7_DTC_THROTTLE_HIGH 0x0123u
#define OPENJ7_DTC_COOLANT_LOW 0x0117u
#define OPENJ7_DTC_COOLANT_HIGH 0x0118u
#define OPENJ7_DTC_AIR_TEMP_LOW 0x0112u
#define OPENJ7_DTC_AIR_TEMP_HIGH 0x0113u
#define OPENJ7_DTC_MAF_LOW 0x0102u
#define OPENJ7_DTC_MAF_HIGH 0x0103u
#define OPENJ7_DTC_INJECTOR_1 0x0201u
#define OPENJ7_DTC_INJECTOR_2 0x0202u
#define OPENJ7_DTC_INJECTOR_3 0x0203u
#define OPENJ7_DTC_INJECTOR_4 0x0204u
#define OPENJ7_DTC_INJECTOR_1_LOW 0x0261u
#define OPENJ7_DTC_INJECTOR_2_LOW 0x0264u
#define OPENJ7_DTC_INJECTOR_3_LOW 0x0267u
#define OPENJ7_DTC_INJECTOR_4_LOW 0x0270u
#define OPENJ7_DTC_INJECTOR_1_HIGH 0x0262u
#define OPENJ7_DTC_INJECTOR_2_HIGH 0x0265u
#define OPENJ7_DTC_INJECTOR_3_HIGH 0x0268u
#define OPENJ7_DTC_INJECTOR_4_HIGH 0x0271u
#define OPENJ7_DTC_ENGINE_NOISE_LOW 0x0327u
#define OPENJ7_DTC_ENGINE_NOISE_HIGH 0x0328u
#define OPENJ7_DTC_OXYGEN_INACTIVE 0x0134u
#define OPENJ7_DTC_EEPROM_ERROR 0x1603u
#define OPENJ7_DTC_POWER_LOSS 0x1602u
#define OPENJ7_DTC_PURGE_VALVE 0x0443u
#define OPENJ7_DTC_PURGE_OPEN 0x1426u
#define OPENJ7_DTC_PURGE_GROUND 0x1425u
#define OPENJ7_DTC_PURGE_SUPPLY 0x1410u
#define OPENJ7_DTC_TIMER1_OVERRUN 0x1610u
#define OPENJ7_DTC_MAIN_CYCLE_OVERRUN 0x1611u
#define OPENJ7_DTC_PROCESSOR_RESET 0x1612u
#define OPENJ7_DTC_ROM_ERROR 0x0601u
#define OPENJ7_DTC_CO_LOW 0x1171u
#define OPENJ7_DTC_CO_HIGH 0x1172u
#define OPENJ7_DTC_KNOCK_SENSOR 0x0325u
#define OPENJ7_DTC_IMMOBILIZER 0x1600u
#define OPENJ7_DTC_SYNC_UNUSED 0x3999u
#define OPENJ7_DTC_MIXTURE_RICH 0x0172u
#define OPENJ7_DTC_MIXTURE_LEAN 0x0171u
#define OPENJ7_DTC_VEHICLE_SPEED 0x0501u
#define OPENJ7_DTC_IDLE_CONTROL 0x0505u
#define OPENJ7_DTC_CRANK_LOW 0x0337u
#define OPENJ7_DTC_CRANK_HIGH 0x0338u
#define OPENJ7_DTC_IDLE_GROUND 0x1513u
#define OPENJ7_DTC_IDLE_SUPPLY 0x1509u
#define OPENJ7_DTC_MISFIRE 0x0300u
#define OPENJ7_DTC_MISFIRE_1 0x0301u
#define OPENJ7_DTC_MISFIRE_2 0x0302u
#define OPENJ7_DTC_MISFIRE_3 0x0303u
#define OPENJ7_DTC_MISFIRE_4 0x0304u

/* Источник 0 резервирует код/маску, но не создаёт выдуманный монитор. */
#define OPENJ7_DTC_SENSOR_NONE 0u
#define OPENJ7_DTC_SENSOR_SNAPSHOT 1u

/* Коды 0105/0120/0100/0115/0110 — OpenJ7 fail-safe, без битов CTP. */

extern OPENJ7_XDATA OpenJ7_DTC_Entry
    g_dtc_list[OPENJ7_DTC_CAPACITY];

void Diagnostics_Process(void);
void Diagnostics_Init(void);
void Diagnostics_Update_Throttle_Monitor(uint8_t throttle_code,
    uint8_t tick_20ms);
void Diagnostics_Update_Voltage_Monitor(uint8_t voltage_raw,
    uint8_t coolant_index, uint8_t engine_running, uint8_t tick_20ms);
void Diagnostics_Update_Lambda_Monitor(uint8_t afr_raw,
    uint8_t engine_running, uint8_t tick_20ms);
void Diagnostics_Update_MAF_Crank_Monitor(uint8_t engine_running,
    uint8_t tick_20ms);
void Diagnostics_Update_Actuator_Monitors(uint8_t voltage_code,
    uint8_t engine_running, uint8_t tick_20ms);
void Diagnostics_Update_System_Voltage_Level(uint8_t voltage_code,
    uint8_t tick_20ms);
#define Process_Diagnostics() Diagnostics_Process()
#if defined(OPENJ7_ENABLE_TEST_API)
void Diagnostics_Set_Throttle_Fault(uint8_t active);
void DTC_Load_From_EEPROM(void);
#endif
uint8_t DTC_Save_To_EEPROM(void);
void Diagnostics_Clear_All_DTCs(void);
void Diagnostics_Restore_Saved_DTC(uint8_t index, uint8_t status);
#if defined(OPENJ7_ENABLE_TEST_API)
uint16_t Diagnostics_DTC_Code_For_EEPROM_Index(uint8_t index);
void Diagnostics_Load_EEPROM_DTC(uint8_t index, uint8_t status,
    uint8_t age);
#endif
uint8_t Diagnostics_Is_DTC_Active(uint16_t code);
uint8_t Diagnostics_Any_DTC_Active(void);
#if defined(OPENJ7_TEST_DTC_MASK)
void Diagnostics_Test_Set_DTC_Mask(uint8_t byte_index, uint8_t value);
void Diagnostics_Test_Set_Lambda_Diagnostic_State(uint8_t state);
void Diagnostics_Test_Set_Map_Monitor_Enabled(uint8_t enabled);
void Diagnostics_Test_Process_Crank_Interval(void);
uint8_t Diagnostics_Test_DTC_Mask_Enabled(uint8_t position);
#endif
uint8_t Diagnostics_Update_Rpm_Threshold_Lamp(uint8_t rpm_index,
    uint8_t rpm_coordinate);
void Diagnostics_Update_Cutoff_Lamp(uint16_t f94a_value);
extern OPENJ7_XDATA uint8_t g_diagnostic_cutoff_lamp_request;
extern OPENJ7_BIT g_diagnostic_lamp_request;
extern OPENJ7_BIT g_dtc_eeprom_dirty;
extern OPENJ7_XDATA uint8_t g_cam_fault_active;
extern OPENJ7_XDATA uint8_t g_stack_overflow;
extern OPENJ7_XDATA uint8_t g_voltage_monitor_expired;
extern OPENJ7_XDATA uint8_t g_diagnostic_second_tick;
extern OPENJ7_XDATA uint8_t g_diagnostic_actuator_flags;

#endif /* OPENJ7_DIAGNOSTICS_H */
