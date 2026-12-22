#ifndef OPENJ7_SENSORS_H
#define OPENJ7_SENSORS_H

#include "common.h"

/* На 8051 этот тип возвращается через carry; на хосте остаётся байтовым. */
#if defined(__SDCC)
typedef __bit Sensors_CTP_Flag;
#else
typedef uint8_t Sensors_CTP_Flag;
#endif

void Sensors_Init(void);
void Sensors_Reset_RPM_State(void);
void Sensors_DPKV_Process_Timeout(void);
#if defined(TRIGGER_60_2)
extern volatile OPENJ7_XDATA uint8_t g_crank_interval_fault;
#endif
void Sensors_Timer1_ISR(void);
void Sensors_VSS_Timer1_ISR(uint8_t line_high);
void Sensors_Update_MAF_Shutdown_Delay(uint8_t voltage_code);
void Sensors_Update_VSS_20ms(void);
#if defined(__SDCC) || defined(__C51__)
/* Прямое чтение volatile XDATA устраняет одноразовую обёртку в ROM. */
#define Sensors_Get_VSS_Speed_Index() (g_sensor_vss_rpm_index)
#else
uint8_t Sensors_Get_VSS_Speed_Index(void);
#endif
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
#define Sensors_Get_VSS_Speed_Raw() (g_sensor_vss_speed_raw)
#else
uint8_t Sensors_Get_VSS_Speed_Raw(void);
#endif
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* В адресной сборке байт CTP фиксирован; чтение без обёртки экономит ROM. */
#define Sensors_Get_Options_5F02() \
    *((OPENJ7_CODE_CONST const uint8_t *)OPENJ7_CTP_FLAG_5F02_CODE_ADDRESS)
#else
uint8_t Sensors_Get_Options_5F02(void);
#endif
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
#define Sensors_Get_Options_5F01() \
    *((OPENJ7_CODE_CONST const uint8_t *)OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS)
#define Sensors_Get_Options_6052() \
    *((OPENJ7_CODE_CONST const uint8_t *)OPENJ7_CTP_FLAG_6052_CODE_ADDRESS)
#else
uint8_t Sensors_Get_Options_5F01(void);
uint8_t Sensors_Get_Options_6052(void);
#endif
/* Прямое чтение CODE сохраняет точную проверку ASM без одноразовой обёртки. */
#define Sensors_CTP_Ignition_Pressure_Mode_Enabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS) & 0x02u) != 0u))
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
#define Sensors_Get_Hardware_6051() \
    *((OPENJ7_CODE_CONST const uint8_t *)OPENJ7_CTP_FLAG_6051_CODE_ADDRESS)
#else
uint8_t Sensors_Get_Hardware_6051(void);
#endif
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* Датчик скорости задаётся CODE[0x6052].4, а не селектором карты. */
#define Sensors_CTP_Has_VSS_Sensor() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_6052_CODE_ADDRESS) & 0x10u) != 0u))
#define Sensors_CTP_Launch_Ignition_Retard_Enabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS) & 0x04u) != 0u))
#define Sensors_CTP_Idle_Adaptation_Disabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS) & 0x40u) != 0u))
#else
uint8_t Sensors_CTP_Has_VSS_Sensor(void);
uint8_t Sensors_CTP_Launch_Ignition_Retard_Enabled(void);
uint8_t Sensors_CTP_Idle_Adaptation_Disabled(void);
#endif
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* Эти флаги читаются только в нескольких местах; прямое чтение убирает
 * четыре короткие функции, которым негде разместиться между калибровками. */
#define Sensors_CTP_Momentary_Idle_Enabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) & 0x01u) != 0u))
#define Sensors_CTP_Has_Oxygen_Sensor() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_6051_CODE_ADDRESS) & 0x01u) != 0u))
#define Sensors_CTP_Wideband_Lambda_Enabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) & 0x08u) != 0u))
#define Sensors_CTP_Has_EGT_Sensor() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) & 0x20u) != 0u))
#else
Sensors_CTP_Flag Sensors_CTP_Momentary_Idle_Enabled(void);
Sensors_CTP_Flag Sensors_CTP_Has_Oxygen_Sensor(void);
Sensors_CTP_Flag Sensors_CTP_Wideband_Lambda_Enabled(void);
Sensors_CTP_Flag Sensors_CTP_Has_EGT_Sensor(void);
#endif
uint8_t Sensors_CTP_Coil_Paired_Mode_Enabled(void);
Sensors_CTP_Flag Sensors_CTP_Has_Phase_Input(void);
Sensors_CTP_Flag Sensors_CTP_Sync_Phase_By_Misfire_Enabled(void);
Sensors_CTP_Flag Sensors_CTP_Overrev_Cylinder_Cutoff_Enabled(void);
Sensors_CTP_Flag Sensors_CTP_Launch_Cylinder_Cutoff_Enabled(void);
Sensors_CTP_Flag Sensors_CTP_Phased_Start_Enabled(void);
#if defined(__SDCC) || defined(__C51__)
#define Sensors_CTP_Coil_Paired_Mode_Enabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) \
        & OPENJ7_CTP_COIL_PAIRED_MASK) != 0u))
#define Sensors_CTP_HIP9011_Enabled() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) \
        & OPENJ7_CTP_HIP9011_MASK) != 0u))
#define Sensors_CTP_Has_Air_Temp_Sensor() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_6051_CODE_ADDRESS) \
        & OPENJ7_CTP_AIR_TEMP_SENSOR_MASK) != 0u))
#if defined(__SDCC)
#define Sensors_CTP_Has_Phase_Input() \
    ((uint8_t)((*((OPENJ7_CODE_CONST const uint8_t *) \
        OPENJ7_CTP_FLAG_6051_CODE_ADDRESS) & 0x20u) != 0u))
#endif
#else
uint8_t Sensors_CTP_Coil_Paired_Mode_Enabled(void);
uint8_t Sensors_CTP_HIP9011_Enabled(void);
uint8_t Sensors_CTP_Has_Air_Temp_Sensor(void);
Sensors_CTP_Flag Sensors_CTP_Has_Phase_Input(void);
#endif
void Phase_Sync_Init(uint8_t has_cam_sensor, uint8_t sync_by_misfire,
    uint8_t phased_start_enabled);
void Sensors_Set_Idle_Active(uint8_t idle_active,
    uint8_t cam_dtc_active);
#define OPENJ7_PHASE_UNKNOWN 0u
#define OPENJ7_PHASE_CRANK_ONLY 1u
#define OPENJ7_PHASE_WAIT_CAM 2u
#define OPENJ7_PHASE_SYNCED_CAM 3u
#define OPENJ7_PHASE_SYNCED_MISFIRE 4u
#define OPENJ7_BENCH_INPUT_RPM 0u
#define OPENJ7_BENCH_INPUT_THROTTLE 1u
#define OPENJ7_BENCH_INPUT_COOLANT 2u
extern OPENJ7_XDATA volatile uint8_t g_phase_index;
extern OPENJ7_XDATA volatile uint8_t g_phase_state;
extern OPENJ7_XDATA volatile uint8_t g_teeth_counter;
extern OPENJ7_BIT volatile g_cam_sync_valid;
uint16_t Sensors_Get_DPKV_Interval(void);
uint8_t Sensors_Take_DPKV_Update(void);
uint8_t Sensors_Take_Crank_Fuel_Event(void);
void Sensors_Update_Phase_Scheduler(uint8_t phase_target);
uint16_t Sensors_Map_Firing_Order_Slots(uint8_t slot, uint8_t paired);
uint8_t Sensors_Get_Firing_Order_Cylinder(uint8_t slot);
#if defined(__SDCC)
void Sensors_INT6_ISR(void) __interrupt (13);
#elif defined(__C51__)
void Sensors_INT6_ISR(void) interrupt 13;
#endif
uint8_t Sensor_Read_Throttle(void);
uint8_t Sensor_Read_MAP(void);
uint16_t Sensor_Read_MAP_Pressure(void);
void Sensors_Update_MAF_Fuel_Load(void);
uint8_t Sensor_Read_Coolant(void);
uint8_t Sensor_Read_Voltage(void);
void Sensor_Update_Heater_Voltage(uint16_t source_rpm_q);
uint8_t Sensor_Read_Air_Temp(void);
uint8_t Sensor_Get_Air_Temperature_Code(void);
uint8_t Sensor_Read_Exhaust_Temp(void);
void Sensor_Update_Expected_Exhaust_Temp(uint16_t airflow_value,
    uint8_t fuel_cut_active);
uint8_t Sensor_Get_Coolant_Temperature_Code(void);
uint8_t Sensor_Get_Charge_Model_Temperature_Code(uint8_t coolant_code);
uint16_t Sensor_Get_F94A_RPM(void);
void Sensors_Publish_RPM_Raw(uint16_t value);
uint16_t Sensors_Get_MAF_Airflow_Or(uint16_t fallback);
uint8_t Sensors_DPKV_Signal_Present(void);
#if defined(OPENJ7_ENABLE_TEST_API)
void Sensors_Set_Cam_Status(uint8_t configured, uint8_t valid);
#endif
#define Sensors_Read_DPDZ() ((uint16_t)Sensor_Read_Throttle())
#define Sensors_Read_DAD() ((uint16_t)Sensor_Read_MAP())
#define Sensors_Read_DTOJ() ((int16_t)Sensor_Read_Coolant())

/* Не нормализованные выборки доступны основному циклу и OLT. */
extern OPENJ7_XDATA uint8_t g_sensor_throttle_raw;
extern OPENJ7_BIT g_sensor_throttle_valid;
extern OPENJ7_XDATA uint8_t g_sensor_throttle_adc_average;
extern OPENJ7_XDATA uint8_t g_sensor_map_raw;
extern OPENJ7_BIT g_sensor_map_valid;
extern OPENJ7_BIT g_sensor_voltage_valid;
extern OPENJ7_XDATA uint16_t g_sensor_maf_airflow;
extern OPENJ7_BIT g_sensor_maf_airflow_valid;
extern OPENJ7_XDATA uint8_t g_sensor_maf_adc_code;
extern OPENJ7_XDATA uint16_t g_sensor_maf_fuel_load;
extern OPENJ7_BIT g_sensor_maf_fuel_load_valid;
extern OPENJ7_XDATA uint8_t g_sensor_coolant_raw;
extern OPENJ7_BIT g_sensor_coolant_valid;
extern OPENJ7_XDATA uint8_t g_sensor_heater_voltage_code;
extern OPENJ7_XDATA uint8_t g_sensor_heater_voltage_coordinate;
extern OPENJ7_XDATA uint8_t g_sensor_air_temp_raw;
extern OPENJ7_BIT g_sensor_air_temp_valid;
extern OPENJ7_BIT g_sensor_air_temp_selector_configured;
extern OPENJ7_XDATA uint8_t g_sensor_air_temp_code;
extern OPENJ7_XDATA uint8_t g_sensor_egt_code;
extern OPENJ7_BIT g_sensor_egt_valid;
extern OPENJ7_XDATA uint16_t g_sensor_egt_expected_q8;
extern OPENJ7_XDATA uint8_t g_sensor_egt_airflow_index;
extern OPENJ7_BIT volatile g_sensor_cam_input_configured;
extern OPENJ7_BIT volatile g_sensor_cam_input_valid;
extern OPENJ7_XDATA volatile uint16_t g_sensor_rpm_raw;
extern OPENJ7_XDATA volatile uint8_t g_sensor_vss_speed_q4;
extern OPENJ7_XDATA volatile uint8_t g_sensor_vss_rpm_index;
extern OPENJ7_XDATA volatile uint8_t g_sensor_vss_speed_raw;
extern OPENJ7_BIT volatile g_sensor_vss_valid;
extern OPENJ7_BIT volatile g_sensor_vehicle_moving;
/* Stage 4: фаза неизвестна до подтверждённого события синхронизации. */
extern OPENJ7_BIT volatile g_phase_sync_active;
extern OPENJ7_XDATA volatile uint8_t g_phase_sync_cylinder;
extern OPENJ7_BIT volatile g_phase_sync_injector_cut;
OPENJ7_BIT Sensors_Phase_Sync_Should_Cut_Cylinder(uint8_t cylinder);
/* ШДК — внешний контроллер; в ЭБУ считывается его аналоговый выход. */
extern OPENJ7_XDATA uint8_t g_sensor_afr;
extern OPENJ7_BIT g_sensor_afr_valid;
extern OPENJ7_BIT g_sensor_lambda_standard_thresholds;
extern OPENJ7_XDATA volatile uint8_t g_sensor_drt_phase_reference;
extern OPENJ7_XDATA uint8_t g_sensor_knock_raw;
extern OPENJ7_BIT g_sensor_knock_valid;
uint8_t Sensor_Read_AFR(uint8_t coolant_code);
uint8_t Sensor_Read_AC_Request_Filter_Bit(void);
void Sensors_Lambda_Notify_Second_Tick(uint8_t heater_active);
extern OPENJ7_BIT g_sensor_narrowband_lean;
extern OPENJ7_BIT g_sensor_lambda_narrowband_mode;
extern OPENJ7_BIT g_sensor_poweroff_pending;
uint8_t Sensor_Read_Knock(void);

/* Значение для software bench; физическое преобразование интервала в RPM
 * пока не определено профилем репера и частотой таймера. */
extern OPENJ7_XDATA volatile uint16_t g_sensor_rpm_bench_input;

#if defined(OPENJ7_SOFTWARE_BENCH)
/* Входы фиксированной команды OLT 0x73 для отдельной стендовой сборки. */
uint8_t Sensors_Bench_Set_Input(uint8_t channel, uint16_t value);
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
void Sensors_Set_Smoke_Inputs(uint8_t throttle, uint8_t map,
    uint8_t coolant, uint16_t crank_interval);
void Sensors_Smoke_Trigger_Capture(uint16_t captured);
#endif

#endif /* OPENJ7_SENSORS_H */
