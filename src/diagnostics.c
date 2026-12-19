#include "diagnostics.h"

#include "calibration.h"
#include "calibration_data.h"
#include "eeprom_store.h"
#include "hal.h"
#include "gtc.h"
#include "knock.h"
#include "idle.h"
#include "lambda.h"
#include "sensors.h"
#include "start.h"

#define DTC_CRANK_SENSOR 0x0335u
#define DTC_AGE_MAX 0xFFu
#define DTC_SLOT_MAP 0u
#define DTC_SLOT_THROTTLE 1u
#define DTC_SLOT_MAF 2u
#define DTC_SLOT_COOLANT OPENJ7_DTC_SLOT_COOLANT
#define DTC_SLOT_AIR_TEMP 4u
#define DTC_SLOT_CRANK 5u
#define DTC_SLOT_CAM 6u
#define DTC_SLOT_OXYGEN_LOW 7u
#define DTC_SLOT_OXYGEN_HIGH 8u
#define DTC_SLOT_STACK 9u
#define DTC_SLOT_ACTUATOR_BASE 10u
/* Номера в EEPROM остаются прежними: ДТВ 18/19, ДПДЗ 22/23. */
#define DTC_SLOT_AIR_TEMP_LOW 18u
#define DTC_SLOT_AIR_TEMP_HIGH 19u
#define DTC_SLOT_COOLANT_LOW 20u
#define DTC_SLOT_COOLANT_HIGH 21u
#define DTC_SLOT_THROTTLE_LOW 22u
#define DTC_SLOT_THROTTLE_HIGH 23u
#define DTC_SLOT_MAF_LOW 24u
#define DTC_SLOT_MAF_HIGH 25u
#define DTC_SLOT_INJECTOR_BASE 26u
#define DTC_SLOT_INJECTOR_LOW_BASE 30u
#define DTC_SLOT_INJECTOR_HIGH_BASE 34u
#define DTC_SLOT_ENGINE_NOISE_LOW 38u
#define DTC_SLOT_ENGINE_NOISE_HIGH 39u
#define DTC_SLOT_OXYGEN_INACTIVE 40u
#define DTC_SLOT_EEPROM_ERROR 41u
#define DTC_SLOT_POWER_LOSS 42u
#define DTC_SLOT_PURGE_VALVE 43u
#define DTC_SLOT_PURGE_OPEN 44u
#define DTC_SLOT_PURGE_GROUND 45u
#define DTC_SLOT_PURGE_SUPPLY 46u
#define DTC_SLOT_TIMER1_OVERRUN 47u
#define DTC_SLOT_MAIN_CYCLE_OVERRUN 48u
#define DTC_SLOT_KNOCK_SENSOR 49u
#define DTC_SLOT_VEHICLE_SPEED 50u
#define DTC_SLOT_PROCESSOR_RESET 51u
#define DTC_SLOT_CRANK_INTERVAL 56u
#define DTC_SLOT_IDLE_CONTROL 59u
#define DTC_MONITOR_CODE_COUNT 52u
#define DTC_EEPROM_CODE_COUNT 69u
/* Снимки есть у префикса и отдельного слота 0505: прежние EEPROM-индексы
 * сохраняются. Неперенесённые мониторы и причины указаны в
 * docs/dtc-mask-audit.md; нулевой источник не считается подключённой диагностикой. */
#if defined(TRIGGER_60_2)
#define DTC_HAS_CRANK_INTERVAL_MONITOR(slot) ((slot) == DTC_SLOT_CRANK_INTERVAL)
#else
#define DTC_HAS_CRANK_INTERVAL_MONITOR(slot) 0
#endif
#define DTC_SENSOR_ID(slot) ((slot) < DTC_MONITOR_CODE_COUNT \
    || DTC_HAS_CRANK_INTERVAL_MONITOR(slot) \
    || (slot) == DTC_SLOT_IDLE_CONTROL \
    ? OPENJ7_DTC_SENSOR_SNAPSHOT : OPENJ7_DTC_SENSOR_NONE)
#define DTC_CTP_CODE_COUNT (DTC_EEPROM_CODE_COUNT - DTC_SLOT_CRANK)
#define DTC_MASK_NOT_IN_CTP 0xFFu

#if DTC_EEPROM_CODE_COUNT > OPENJ7_DTC_CAPACITY
#error DTC_code_table_exceeds_runtime_capacity
#endif

#if defined(OPENJ7_FIXED_LAYOUT) && !defined(OPENJ7_TEST_DTC_MASK)
extern OPENJ7_CODE_CONST const uint8_t Calibration_Fixed_Flag_60DA;
#endif

static OPENJ7_CODE_CONST const uint16_t dtc_eeprom_codes[DTC_EEPROM_CODE_COUNT] = {
    OPENJ7_DTC_MAP_SENSOR,
    OPENJ7_DTC_THROTTLE_SENSOR,
    OPENJ7_DTC_MAF_SENSOR,
    OPENJ7_DTC_COOLANT_SENSOR,
    OPENJ7_DTC_AIR_TEMP_SENSOR,
    DTC_CRANK_SENSOR,
    OPENJ7_DTC_CAM_SENSOR,
    OPENJ7_DTC_OXYGEN_LOW,
    OPENJ7_DTC_OXYGEN_HIGH,
    OPENJ7_DTC_RAM_ERROR,
    OPENJ7_DTC_FAN_RELAY,
    OPENJ7_DTC_FUEL_PUMP_CONTROL,
    OPENJ7_DTC_FUEL_PUMP_OPEN,
    OPENJ7_DTC_FUEL_PUMP_SHORT,
    OPENJ7_DTC_IDLE_ACTUATOR,
    OPENJ7_DTC_OXYGEN_HEATER,
    OPENJ7_DTC_SYSTEM_VOLTAGE_LOW,
    OPENJ7_DTC_SYSTEM_VOLTAGE_HIGH,
    OPENJ7_DTC_AIR_TEMP_LOW,
    OPENJ7_DTC_AIR_TEMP_HIGH,
    OPENJ7_DTC_COOLANT_LOW,
    OPENJ7_DTC_COOLANT_HIGH,
    OPENJ7_DTC_THROTTLE_LOW,
    OPENJ7_DTC_THROTTLE_HIGH,
    OPENJ7_DTC_MAF_LOW,
    OPENJ7_DTC_MAF_HIGH,
    OPENJ7_DTC_INJECTOR_1,
    OPENJ7_DTC_INJECTOR_2,
    OPENJ7_DTC_INJECTOR_3,
    OPENJ7_DTC_INJECTOR_4,
    OPENJ7_DTC_INJECTOR_1_LOW,
    OPENJ7_DTC_INJECTOR_2_LOW,
    OPENJ7_DTC_INJECTOR_3_LOW,
    OPENJ7_DTC_INJECTOR_4_LOW,
    OPENJ7_DTC_INJECTOR_1_HIGH,
    OPENJ7_DTC_INJECTOR_2_HIGH,
    OPENJ7_DTC_INJECTOR_3_HIGH,
    OPENJ7_DTC_INJECTOR_4_HIGH,
    OPENJ7_DTC_ENGINE_NOISE_LOW,
    OPENJ7_DTC_ENGINE_NOISE_HIGH,
    OPENJ7_DTC_OXYGEN_INACTIVE,
    OPENJ7_DTC_EEPROM_ERROR,
    OPENJ7_DTC_POWER_LOSS,
    OPENJ7_DTC_PURGE_VALVE,
    OPENJ7_DTC_PURGE_OPEN,
    OPENJ7_DTC_PURGE_GROUND,
    OPENJ7_DTC_PURGE_SUPPLY,
    OPENJ7_DTC_TIMER1_OVERRUN,
    OPENJ7_DTC_MAIN_CYCLE_OVERRUN,
    OPENJ7_DTC_KNOCK_SENSOR,
    OPENJ7_DTC_VEHICLE_SPEED,
    OPENJ7_DTC_PROCESSOR_RESET,
    OPENJ7_DTC_ROM_ERROR,
    OPENJ7_DTC_CO_LOW,
    OPENJ7_DTC_CO_HIGH,
    OPENJ7_DTC_IMMOBILIZER,
    OPENJ7_DTC_SYNC_UNUSED,
    OPENJ7_DTC_MIXTURE_RICH,
    OPENJ7_DTC_MIXTURE_LEAN,
    OPENJ7_DTC_IDLE_CONTROL,
    OPENJ7_DTC_CRANK_LOW,
    OPENJ7_DTC_CRANK_HIGH,
    OPENJ7_DTC_IDLE_GROUND,
    OPENJ7_DTC_IDLE_SUPPLY,
    OPENJ7_DTC_MISFIRE,
    OPENJ7_DTC_MISFIRE_1,
    OPENJ7_DTC_MISFIRE_2,
    OPENJ7_DTC_MISFIRE_3,
    OPENJ7_DTC_MISFIRE_4
};

static OPENJ7_CODE_CONST const uint8_t
    dtc_mask_positions[DTC_CTP_CODE_COUNT] = {
    0u, 4u, 12u, 20u, 6u, 56u, 57u, 58u, 59u, 36u, 3u, 8u, 16u,
    10u, 18u, 11u, 19u, 13u, 21u, 14u, 22u,
    40u, 41u, 42u, 43u, 44u, 45u, 46u, 47u,
    48u, 49u, 50u, 51u, 15u, 23u, 27u, 2u, 33u,
    52u, 53u, 54u, 55u, 1u, 32u, 24u, 30u, 5u, 7u, 9u, 17u,
    25u, 26u, 28u, 29u, 31u, 34u, 35u, 37u,
    38u, 39u, 60u, 61u, 62u, 63u
};

#if defined(OPENJ7_TEST_DTC_MASK)
static OPENJ7_XDATA uint8_t dtc_mask_test_bytes[8];
static uint8_t dtc_test_map_monitor_enabled = 1u;
#elif defined(OPENJ7_FIXED_LAYOUT)
static OPENJ7_CODE_CONST const uint16_t dtc_ctp_mask_addresses[8] = {
    0x60DAu, 0x60DBu, 0x60DCu, 0x60DDu,
    0x5FADu, 0x5FB0u, 0x5FB1u, 0x5FB2u
};
#endif

OPENJ7_XDATA OpenJ7_DTC_Entry
    g_dtc_list[OPENJ7_DTC_CAPACITY];
OPENJ7_BIT g_diagnostic_lamp_request;
OPENJ7_XDATA uint8_t g_diagnostic_cutoff_lamp_request;
OPENJ7_BIT g_dtc_eeprom_dirty;
OPENJ7_XDATA uint8_t g_stack_overflow;
OPENJ7_XDATA uint8_t g_voltage_monitor_expired;
OPENJ7_XDATA uint8_t g_diagnostic_second_tick;

static OPENJ7_BIT throttle_fault_active;
OPENJ7_XDATA uint8_t g_cam_fault_active;
static OPENJ7_XDATA uint8_t throttle_low_ticks;
static OPENJ7_XDATA uint8_t throttle_high_ticks;
static OPENJ7_XDATA uint16_t voltage_monitor_ticks;
static OPENJ7_XDATA uint8_t lambda_fault_seconds;
static OPENJ7_XDATA uint8_t lambda_fault_subsecond_ticks;
static OPENJ7_XDATA uint8_t lambda_diagnostic_state;
static OPENJ7_XDATA uint8_t actuator_monitor_subticks;
static OPENJ7_XDATA uint8_t idle_monitor_seconds;
static OPENJ7_XDATA uint8_t pump_monitor_seconds;
static OPENJ7_XDATA uint8_t fan_monitor_seconds;
static OPENJ7_XDATA uint8_t heater_monitor_seconds;
static OPENJ7_XDATA uint8_t voltage_level_ticks;
static OPENJ7_XDATA uint8_t maf_crank_monitor_subticks;
static OPENJ7_XDATA uint8_t maf_crank_diagnostic_seconds;
static OPENJ7_XDATA uint8_t maf_crank_threshold;
static OPENJ7_XDATA uint8_t maf_crank_filtered;
static OPENJ7_XDATA uint8_t maf_crank_baseline_initialized;
static OPENJ7_BIT maf_crank_fault_active;
OPENJ7_XDATA uint8_t g_diagnostic_actuator_flags;
/* Мониторы заполняют снимок, затем единый обход применяет маску и возраст DTC.
 * XDATA исключает сохранение живых локальных значений перед каждым вызовом. */
static OPENJ7_XDATA uint8_t dtc_conditions[DTC_EEPROM_CODE_COUNT];
/* Обработчик DTC вызывается из главного цикла; временные значения не нужны ISR. */
static OPENJ7_XDATA uint16_t dtc_update_code;
static OPENJ7_XDATA uint8_t dtc_update_old_status;
static OPENJ7_XDATA uint8_t dtc_age_this_call;
static OPENJ7_XDATA uint8_t dtc_throttle_low_fault;
static OPENJ7_XDATA uint8_t dtc_throttle_high_fault;
static OPENJ7_XDATA uint8_t dtc_coolant_high_fault;
static OPENJ7_XDATA uint8_t dtc_crank_fault;
static OPENJ7_XDATA uint8_t dtc_injector_status;
static OPENJ7_XDATA uint8_t knock_diagnostic_pending;
static OPENJ7_XDATA uint8_t vss_diagnostic_seconds;
static OPENJ7_XDATA uint8_t vss_diagnostic_fault;

#if defined(OPENJ7_TEST_DTC_MASK)
static uint8_t dtc_mask_enabled(uint8_t position)
{
    if (position >= 64u) {
        return 0u;
    }
    return (uint8_t)((dtc_mask_test_bytes[position >> 3]
        & (uint8_t)(1u << (position & 7u))) != 0u);
}
#endif

#if defined(OPENJ7_TEST_DTC_MASK)
static void update_dtc(uint8_t slot);

void Diagnostics_Test_Set_DTC_Mask(uint8_t byte_index, uint8_t value)
{
    if (byte_index < 8u) {
        dtc_mask_test_bytes[byte_index] = value;
    }
}

uint8_t Diagnostics_Test_DTC_Mask_Enabled(uint8_t position)
{
    return dtc_mask_enabled(position);
}

void Diagnostics_Test_Set_Lambda_Diagnostic_State(uint8_t state)
{
    lambda_diagnostic_state = state;
}

void Diagnostics_Test_Set_Map_Monitor_Enabled(uint8_t enabled)
{
    dtc_test_map_monitor_enabled = enabled != 0u ? 1u : 0u;
}

void Diagnostics_Test_Process_Crank_Interval(void)
{
#if defined(TRIGGER_60_2)
    dtc_conditions[DTC_SLOT_CRANK_INTERVAL] = g_crank_interval_fault;
    update_dtc(DTC_SLOT_CRANK_INTERVAL);
#endif
}
#endif

#if defined(OPENJ7_TEST_DTC_MASK) || defined(OPENJ7_FIXED_LAYOUT)
static uint8_t dtc_slot_mask_enabled(uint8_t slot)
{
    uint8_t position;

    if (slot < DTC_SLOT_CRANK) {
        return 1u;
    }
    position = dtc_mask_positions[slot - DTC_SLOT_CRANK];
#if defined(OPENJ7_TEST_DTC_MASK)
    return (uint8_t)((dtc_mask_test_bytes[position >> 3]
        & (uint8_t)(1u << (position & 7u))) != 0u);
#else
    return (uint8_t)(((Calibration_Map_Ptr)dtc_ctp_mask_addresses[position >> 3])[0]
        & (uint8_t)(1u << (position & 7u)));
#endif
}
#elif defined(OPENJ7_ALLOW_UNMASKED_DTC)
/* Только для явно помеченных стендовых и измерительных сборок. */
#define dtc_slot_mask_enabled(slot) 1u
#else
#error DTC_mask_requires_fixed_layout_or_explicit_test_policy
#endif

static void update_dtc(uint8_t slot)
{
    uint8_t active = dtc_conditions[slot];
    uint8_t mask_position;
    OpenJ7_DTC_Entry OPENJ7_XDATA *entry;

    if (slot == DTC_SLOT_CAM) {
        g_cam_fault_active = active;
    }
    if (active != 0u && slot >= DTC_SLOT_CRANK) {
        uint8_t mask_value;

        mask_position = dtc_mask_positions[slot - DTC_SLOT_CRANK];
#if defined(OPENJ7_TEST_DTC_MASK)
        mask_value = dtc_mask_test_bytes[mask_position >> 3];
#else
        mask_value = ((Calibration_Map_Ptr)dtc_ctp_mask_addresses[
            mask_position >> 3])[0];
#endif
        if ((mask_value & (uint8_t)(1u << (mask_position & 7u))) == 0u) {
            active = 0u;
        }
    }
    dtc_update_code = dtc_eeprom_codes[slot];
    entry = &g_dtc_list[slot];
    dtc_update_old_status = entry->status;
    if (active != 0u) {
        if (entry->code != dtc_update_code
                || dtc_update_old_status != OPENJ7_DTC_STATUS_ACTIVE) {
            g_dtc_eeprom_dirty = 1u;
        }
        entry->code = dtc_update_code;
        entry->status = OPENJ7_DTC_STATUS_ACTIVE;
        entry->age = DTC_AGE_MAX;
        return;
    }

    if (entry->code == dtc_update_code) {
        if (entry->age > 1u) {
            if (dtc_update_old_status != OPENJ7_DTC_STATUS_STORED) {
                g_dtc_eeprom_dirty = 1u;
            }
            entry->status = OPENJ7_DTC_STATUS_STORED;
            if (dtc_age_this_call != 0u) {
                --entry->age;
            }
        } else if (dtc_age_this_call != 0u) {
            entry->code = 0u;
            entry->status = OPENJ7_DTC_STATUS_INACTIVE;
            entry->age = 0u;
            g_dtc_eeprom_dirty = 1u;
        } else {
            entry->status = OPENJ7_DTC_STATUS_STORED;
        }
    }
}

#if defined(OPENJ7_ENABLE_TEST_API)
uint16_t Diagnostics_DTC_Code_For_EEPROM_Index(uint8_t index)
{
    return index < DTC_EEPROM_CODE_COUNT ? dtc_eeprom_codes[index] : 0u;
}

void Diagnostics_Load_EEPROM_DTC(uint8_t index, uint8_t status, uint8_t age)
#else
void Diagnostics_Restore_Saved_DTC(uint8_t index, uint8_t status)
#endif
{
    OPENJ7_XDATA OpenJ7_DTC_Entry *entry;

    if (DTC_SENSOR_ID(index) == OPENJ7_DTC_SENSOR_NONE) {
        return;
    }
    if (status == OPENJ7_DTC_STATUS_ACTIVE
            && (index == DTC_SLOT_STACK || !dtc_slot_mask_enabled(index))) {
        status = OPENJ7_DTC_STATUS_STORED;
    }
    entry = &g_dtc_list[index];
    entry->code = dtc_eeprom_codes[index];
    entry->status = status;
#if defined(OPENJ7_ENABLE_TEST_API)
    entry->age = status == OPENJ7_DTC_STATUS_INACTIVE ? 0u : age;
#else
    entry->age = status == OPENJ7_DTC_STATUS_INACTIVE ? 0u : DTC_AGE_MAX;
#endif
}

#if defined(OPENJ7_ENABLE_TEST_API)
void Diagnostics_Restore_Saved_DTC(uint8_t index, uint8_t status)
{
    Diagnostics_Load_EEPROM_DTC(index, status, DTC_AGE_MAX);
}
#endif

void Diagnostics_Clear_All_DTCs(void)
{
    uint8_t index;

    g_stack_overflow = 0u;
    for (index = 0u; index < OPENJ7_DTC_CAPACITY; ++index) {
        g_dtc_list[index].code = 0u;
        g_dtc_list[index].status = OPENJ7_DTC_STATUS_INACTIVE;
        g_dtc_list[index].age = 0u;
    }
}

#if defined(OPENJ7_ENABLE_TEST_API)
void DTC_Load_From_EEPROM(void)
{
    (void)EEPROMStore_Load_All();
    g_dtc_eeprom_dirty = 0u;
}

#endif

uint8_t DTC_Save_To_EEPROM(void)
{
    return EEPROMStore_Commit_If_Dirty();
}

#if defined(OPENJ7_ENABLE_TEST_API)
void Diagnostics_Set_Throttle_Fault(uint8_t active)
{
    throttle_fault_active = active != 0u ? 1u : 0u;
}

#endif

void Diagnostics_Update_Throttle_Monitor(uint8_t throttle_code,
    uint8_t tick_20ms)
{
    uint8_t minimum;
    uint8_t maximum;
    uint8_t period;

    if (tick_20ms == 0u) {
        return;
    }
    if (g_sensor_throttle_valid == 0u) {
        throttle_low_ticks = 0u;
        throttle_high_ticks = 0u;
        return;
    }
    minimum = Calibration_Scalar_J7_463_minimalnoe_napryazhenie_dpdz[0];
    maximum = Calibration_Scalar_J7_464_maksimalnoe_napryazhenie_dpdz[0];
    period = Calibration_Scalar_J7_465_period_dlya_diagnostiki_dpdz[0];
    if (throttle_code < minimum) {
        throttle_high_ticks = 0u;
        if (throttle_low_ticks != 0xFFu) {
            ++throttle_low_ticks;
        }
        if (throttle_low_ticks > period) {
            throttle_fault_active = 1u;
        }
    } else if (throttle_code >= maximum) {
        throttle_low_ticks = 0u;
        if (throttle_high_ticks != 0xFFu) {
            ++throttle_high_ticks;
        }
        if (throttle_high_ticks > period) {
            throttle_fault_active = 1u;
        }
    } else {
        throttle_low_ticks = 0u;
        throttle_high_ticks = 0u;
        throttle_fault_active = 0u;
    }
}

void Diagnostics_Process(void)
{
    uint8_t map_monitor_enabled;
    uint8_t throttle_period =
        Calibration_Scalar_J7_465_period_dlya_diagnostiki_dpdz[0];
    uint8_t map_fault;
    uint8_t coolant_min =
        Calibration_Scalar_J7_459_min_napryazhenie_atsp_dtozh_dlya_diagnostiki[0];
    uint8_t coolant_monitor_enabled = (uint8_t)(g_start_run_elapsed_seconds
        >= Calibration_Scalar_J7_329_zaderzhka_kontrolya_temperatury_dvigatelya_posle_puska[0]);
    uint8_t coolant_low_fault = (uint8_t)(g_sensor_coolant_valid != 0u
        && coolant_monitor_enabled != 0u
        && g_sensor_coolant_raw < coolant_min);
    uint8_t coolant_signal_fault = (uint8_t)(g_sensor_coolant_valid == 0u
        && coolant_monitor_enabled != 0u);
    uint8_t maf_low_fault = 0u;
    uint8_t maf_high_fault = 0u;
    uint8_t air_sensor_enabled = (uint8_t)(
        g_sensor_air_temp_selector_configured != 0u
        && Sensors_CTP_Has_Air_Temp_Sensor() != 0u);
    uint8_t air_invalid_fault = 0u;
    uint8_t cam_fault = (g_sensor_cam_input_configured != 0u
        && Calibration_Rpm_Runtime(g_sensor_rpm_raw)
            >= Calibration_Scalar_J7_486_porog_zapreta_diagnostiki_datchika_faz[0]
        && g_sensor_cam_input_valid == 0u) ? 1u : 0u;

    dtc_age_this_call = 0u;
    dtc_throttle_low_fault = (uint8_t)(g_sensor_throttle_valid != 0u
        && throttle_low_ticks > throttle_period);
    dtc_throttle_high_fault = (uint8_t)(g_sensor_throttle_valid != 0u
        && throttle_high_ticks > throttle_period);
    dtc_coolant_high_fault = (uint8_t)(g_sensor_coolant_valid != 0u
        && coolant_monitor_enabled != 0u
        && g_sensor_coolant_raw
            >= Calibration_Scalar_J7_460_maks_napryazhenie_atsp_dtozh_dlya_diagnostiki[0]);
    dtc_crank_fault = (g_start_starter_active != 0u
        && Start_Crank_DPKV_Qualified() != 0u
        && Sensors_DPKV_Signal_Present() == 0u) ? 1u : 0u;

    if (g_diagnostic_second_tick == 1u) {
        /* 2 означает, что секундное событие уже обработано. Остальные
         * потребители проверяют только ненулевое состояние; тик сбрасывается
         * в начале следующего 20-мс окна. */
        g_diagnostic_second_tick = 2u;
        dtc_age_this_call = 1u;
    }

    /* CODE[0x5F02].0 выбирает ДАД; в режиме ДМРВ main намеренно обнуляет
     * g_sensor_map_raw, поэтому проверку порогов надо в этом режиме выключить.
     * Связь порогов с физическим обрывом ДАД требует стендовой проверки.
     */
#if defined(OPENJ7_TEST_DTC_MASK)
    map_monitor_enabled = dtc_test_map_monitor_enabled;
#else
    map_monitor_enabled =
        (uint8_t)((Sensors_Get_Options_5F02() & 0x01u) != 0u);
#endif
    map_fault = (uint8_t)(map_monitor_enabled != 0u
        && (g_sensor_map_valid == 0u
        || g_sensor_map_raw
            <= Calibration_Scalar_J7_351_min_napryazhenie_atsp_dad_dlya_diagnostiki[0]
        || g_sensor_map_raw
            > Calibration_Scalar_J7_352_maks_napryazhenie_atsp_dad_dlya_diagnostiki[0]));

    /* Возраст DTC уменьшается один раз за секундный импульс. */
    dtc_conditions[DTC_SLOT_MAP] = map_fault;
    dtc_conditions[DTC_SLOT_THROTTLE] = (uint8_t)(
        throttle_fault_active != 0u || g_sensor_throttle_valid == 0u);
    dtc_conditions[DTC_SLOT_COOLANT] =
        (uint8_t)(coolant_signal_fault | coolant_low_fault
            | dtc_coolant_high_fault);
    dtc_conditions[DTC_SLOT_THROTTLE_LOW] = dtc_throttle_low_fault;
    dtc_conditions[DTC_SLOT_THROTTLE_HIGH] = dtc_throttle_high_fault;
    dtc_conditions[DTC_SLOT_COOLANT_LOW] = coolant_low_fault;
    dtc_conditions[DTC_SLOT_COOLANT_HIGH] = dtc_coolant_high_fault;
    dtc_conditions[DTC_SLOT_CRANK] =
        (uint8_t)(dtc_crank_fault != 0u || maf_crank_fault_active != 0u);
    dtc_conditions[DTC_SLOT_CAM] = cam_fault;
    dtc_conditions[DTC_SLOT_OXYGEN_LOW] =
        lambda_diagnostic_state == 0x81u;
    dtc_conditions[DTC_SLOT_OXYGEN_HIGH] = lambda_diagnostic_state == 0x82u;
    dtc_conditions[DTC_SLOT_OXYGEN_INACTIVE] =
        lambda_diagnostic_state == 0x83u;
    dtc_conditions[DTC_SLOT_STACK] = g_stack_overflow;
    dtc_conditions[DTC_SLOT_EEPROM_ERROR] = g_eeprom_store_error;
    dtc_conditions[DTC_SLOT_POWER_LOSS] = g_voltage_monitor_expired;
    if (g_sensor_maf_fuel_load_valid != 0u) {
        uint16_t fuel_load = g_sensor_maf_fuel_load;
        uint8_t high_byte = (uint8_t)(fuel_load >> 8);
        uint8_t min_limit =
            Calibration_Scalar_J7_457_minimalnyy_raskhod_vozdukha_dlya_diagnostiki_dmrv[0];
        uint8_t maf_limit =
            Calibration_Scalar_J7_458_maksimalnyy_raskhod_vozdukha_dlya_diagnostiki_dmrv[0];

        /* ASM code_177E/1847 checks F808:F809 and raw F80C, not one sample. */
        maf_high_fault = (uint8_t)(high_byte != 0u
            && high_byte >= maf_limit);
        maf_low_fault = (uint8_t)(high_byte == 0u
            && (uint8_t)fuel_load < min_limit
            && g_sensor_maf_adc_code < 7u
            && Start_Is_Cranking() == 0u);
    }
    dtc_conditions[DTC_SLOT_MAF] = (uint8_t)(maf_low_fault | maf_high_fault);
    dtc_conditions[DTC_SLOT_MAF_LOW] = maf_low_fault;
    dtc_conditions[DTC_SLOT_MAF_HIGH] = maf_high_fault;
    if (knock_diagnostic_pending != 0u) {
        knock_diagnostic_pending = 0u;
        Knock_Update_Sensor_Diagnostic((uint8_t)(maf_low_fault | maf_high_fault));
    }
    dtc_conditions[DTC_SLOT_KNOCK_SENSOR] = g_knock_sensor_error;
    if (g_sensor_air_temp_valid != 0u) {
        uint8_t air_min =
            Calibration_Scalar_J7_461_min_napryazhenie_atsp_dtv_dlya_diagnostiki[0];
        uint8_t air_max =
            Calibration_Scalar_J7_462_maks_napryazhenie_atsp_dtv_dlya_diagnostiki[0];
        uint8_t air_monitor_enabled = (uint8_t)(g_start_run_elapsed_seconds
            >= Calibration_Scalar_J7_333_zaderzhka_kontrolya_temperatury_vozdukha_posle_puska[0]);
        uint8_t air_low_fault = (uint8_t)(air_sensor_enabled != 0u
            && g_sensor_air_temp_valid != 0u
            && air_monitor_enabled != 0u
            && g_sensor_air_temp_raw < air_min);
        uint8_t air_high_fault = (uint8_t)(air_sensor_enabled != 0u
            && g_sensor_air_temp_valid != 0u
            && air_monitor_enabled != 0u
            && g_sensor_air_temp_raw >= air_max);
        air_invalid_fault = (uint8_t)(air_sensor_enabled != 0u
            && g_sensor_air_temp_valid == 0u
            && air_monitor_enabled != 0u);
        uint8_t air_fault = (uint8_t)(air_invalid_fault
            | air_low_fault | air_high_fault);

        if (air_fault != 0u) {
            g_sensor_air_temp_code =
                Calibration_Scalar_J7_500_raschetnaya_temperatura_pri_avarii_dtv[0];
        }
        dtc_conditions[DTC_SLOT_AIR_TEMP] = air_fault;
        dtc_conditions[DTC_SLOT_AIR_TEMP_LOW] = air_low_fault;
        dtc_conditions[DTC_SLOT_AIR_TEMP_HIGH] = air_high_fault;
    }
    {
        uint8_t pair;

        dtc_injector_status = g_da10_diagnostic_status[0];

        for (pair = 0u; pair < 4u; ++pair) {
            /* Пары DA10 от младшей к старшей относятся к цилиндрам 3, 2, 1, 4. */
            uint8_t cylinder = (uint8_t)((2u - pair) & 0x03u);
            uint8_t status = (uint8_t)(dtc_injector_status & 0x03u);
            dtc_injector_status >>= 2;

            /* code_B126 assigns state 1, 0 and 2 to F9C4, F9C4+4 and
             * F9C5 respectively; CTP masks those three bit banks. */
            dtc_conditions[DTC_SLOT_INJECTOR_BASE + cylinder] =
                (uint8_t)(status == 1u);
            dtc_conditions[DTC_SLOT_INJECTOR_LOW_BASE + cylinder] =
                (uint8_t)(status == 0u);
            dtc_conditions[DTC_SLOT_INJECTOR_HIGH_BASE + cylinder] =
                (uint8_t)(status == 2u);
        }
    }
    dtc_conditions[DTC_SLOT_ENGINE_NOISE_LOW] = g_knock_noise_low_error;
    dtc_conditions[DTC_SLOT_ENGINE_NOISE_HIGH] = g_knock_noise_high_error;
    {
        uint8_t status = (uint8_t)(g_da10_diagnostic_status[3] & 0x30u);

        /* code_B1E6..B21A: F9CD.5:4 -> F9C5.4..7, без задержки.
         * 11 — исправно; общий 0443 сопровождает любую из трёх ошибок. */
        dtc_conditions[DTC_SLOT_PURGE_VALVE] = (uint8_t)(status != 0x30u);
        dtc_conditions[DTC_SLOT_PURGE_OPEN] = (uint8_t)(status == 0x10u);
        dtc_conditions[DTC_SLOT_PURGE_GROUND] = (uint8_t)(status == 0u);
        dtc_conditions[DTC_SLOT_PURGE_SUPPLY] = (uint8_t)(status == 0x20u);
    }
    dtc_conditions[DTC_SLOT_TIMER1_OVERRUN] = g_hal_timer1_overrun;
    dtc_conditions[DTC_SLOT_MAIN_CYCLE_OVERRUN] = g_hal_main_cycle_overrun;
    dtc_conditions[DTC_SLOT_VEHICLE_SPEED] = vss_diagnostic_fault;
    dtc_conditions[DTC_SLOT_PROCESSOR_RESET] = g_hal_processor_reset;
#if defined(TRIGGER_60_2)
    dtc_conditions[DTC_SLOT_CRANK_INTERVAL] = g_crank_interval_fault;
#endif
    dtc_conditions[DTC_SLOT_IDLE_CONTROL] = g_idle_control_fault;
    {
        uint8_t slot;
        uint8_t actuator_faults = g_diagnostic_actuator_flags;

        for (slot = DTC_SLOT_ACTUATOR_BASE;
                slot < DTC_SLOT_AIR_TEMP_LOW; ++slot) {
            dtc_conditions[slot] = (uint8_t)(actuator_faults & 0x01u);
            actuator_faults >>= 1;
        }
    }
    {
        uint8_t slot;

        for (slot = 0u; slot < DTC_EEPROM_CODE_COUNT; ++slot) {
            if (DTC_SENSOR_ID(slot) == OPENJ7_DTC_SENSOR_NONE) {
                continue;
            }
            /* Без валидного ADC нельзя обновлять DTC направления порога. */
            if ((g_sensor_throttle_valid == 0u
                    && (slot == DTC_SLOT_THROTTLE_LOW
                        || slot == DTC_SLOT_THROTTLE_HIGH))
                    || (g_sensor_coolant_valid == 0u
                        && (slot == DTC_SLOT_COOLANT_LOW
                            || slot == DTC_SLOT_COOLANT_HIGH))) {
                continue;
            }
            if ((slot == DTC_SLOT_AIR_TEMP
                    || slot == DTC_SLOT_AIR_TEMP_LOW
                    || slot == DTC_SLOT_AIR_TEMP_HIGH)
                    && (air_sensor_enabled == 0u
                        || (g_sensor_air_temp_valid == 0u
                            && slot != DTC_SLOT_AIR_TEMP))) {
                continue;
            }
            update_dtc(slot);
        }
    }
}

void Diagnostics_Update_Lambda_Monitor(uint8_t afr_raw,
    uint8_t engine_running, uint8_t tick_20ms)
{
    uint8_t low_limit;
    uint8_t high_limit;
    uint8_t candidate;
    uint8_t timeout_ticks;

    if (tick_20ms == 0u) {
        return;
    }
    if (g_sensor_lambda_narrowband_mode == 0u || engine_running == 0u) {
        lambda_fault_seconds = 0u;
        lambda_fault_subsecond_ticks = 0u;
        lambda_diagnostic_state = 0u;
        return;
    }

    low_limit = Calibration_Scalar_J7_469_min_napryazhenie_atsp_dk_dlya_diagnostiki[0];
    high_limit = Calibration_Scalar_J7_470_maks_napryazhenie_atsp_dk_dlya_diagnostiki[0];
    candidate = afr_raw <= low_limit ? 1u
        : (afr_raw > high_limit ? 2u : 0u);
    if (candidate == 0u) {
        if (g_sensor_afr_valid == 0u) {
            candidate = 3u;
        } else {
            lambda_fault_seconds = 0u;
            lambda_fault_subsecond_ticks = 0u;
            lambda_diagnostic_state = 0u;
            return;
        }
    }

    /* В ASM CODE[0x5F90] выбирается внутри NBL_LEARN при RAM_2B.4.
     * C-эквивалент этой защёлки ставится только при входе в NB learning. */
    if (candidate == 3u) {
        timeout_ticks =
            Calibration_Scalar_J7_474_maks_vremya_neakt_dk_diag_nagrevatelya[0];
    } else if (g_lambda_nb_learning_state_ready != 0u) {
        timeout_ticks =
            Calibration_Scalar_J7_480_vremya_dlya_fiksatsii_oshibki_dk[0];
    } else if (candidate == 1u) {
        timeout_ticks =
            Calibration_Scalar_J7_481_period_diagn_oshibki_nizkogo_urovnya_dk[0];
    } else {
        timeout_ticks =
            Calibration_Scalar_J7_482_period_diagn_oshibki_vysokogo_urovnya_dk[0];
    }

    if ((lambda_diagnostic_state & 0x7Fu) != candidate) {
        lambda_fault_seconds = 0u;
        lambda_fault_subsecond_ticks = 0u;
        lambda_diagnostic_state = candidate;
    }
    if ((lambda_diagnostic_state & 0x80u) == 0u) {
        if (lambda_fault_subsecond_ticks < 49u) {
            ++lambda_fault_subsecond_ticks;
        } else {
            lambda_fault_subsecond_ticks = 0u;
            /* ASM сравнивает прежний F8C3 с порогом до инкремента. */
            if (lambda_fault_seconds > timeout_ticks) {
                lambda_diagnostic_state |= 0x80u;
                return;
            }
            if (lambda_fault_seconds != 0xFFu) {
                ++lambda_fault_seconds;
            }
        }
    }
}

void Diagnostics_Update_MAF_Crank_Monitor(uint8_t engine_running,
    uint8_t tick_20ms)
{
    uint8_t raw;
    uint16_t filter_value;

    if (tick_20ms == 0u) {
        return;
    }
    if ((Sensors_Get_Options_5F02() & 0x01u) != 0u) {
        maf_crank_monitor_subticks = 0u;
        maf_crank_diagnostic_seconds = 0u;
        return;
    }

    raw = g_sensor_maf_adc_code;
    if (maf_crank_baseline_initialized == 0u) {
        maf_crank_baseline_initialized = 1u;
        if (raw >= 0x28u && raw < 0x3Cu) {
            maf_crank_threshold = (uint8_t)(raw
                + Calibration_Scalar_J7_484_smeschenie_napr_dmrv_dlya_diagnostiki_dpkv[0]);
            maf_crank_filtered = raw;
            maf_crank_baseline_initialized = 2u;
        }
        return;
    }
    if (maf_crank_baseline_initialized != 2u || engine_running == 0u
            || g_sensor_maf_airflow_valid == 0u) {
        maf_crank_monitor_subticks = 0u;
        maf_crank_diagnostic_seconds = 0u;
        return;
    }
    if (maf_crank_monitor_subticks < 49u) {
        ++maf_crank_monitor_subticks;
        return;
    }
    maf_crank_monitor_subticks = 0u;

    /* code_B6AB: fixed-point filter with the initialized R1:R2 = 0x032E. */
    filter_value = (uint16_t)((uint16_t)raw + 0x032Eu
        - maf_crank_filtered + 8u);
    maf_crank_filtered = (uint8_t)(filter_value >> 4);
    if (maf_crank_filtered <= maf_crank_threshold) {
        maf_crank_diagnostic_seconds = 0u;
        return;
    }
    if (maf_crank_diagnostic_seconds != 0xFFu) {
        ++maf_crank_diagnostic_seconds;
    }
    if (maf_crank_diagnostic_seconds
            > Calibration_Scalar_J7_485_period_dlya_diagnostiki_dpkv[0]) {
        maf_crank_fault_active = 1u;
    }
}

void Diagnostics_Update_Voltage_Monitor(uint8_t voltage_raw,
    uint8_t coolant_index, uint8_t engine_running)
{
    uint8_t low_limit =
        Calibration_Scalar_J7_426_napryazhenie_otklyucheniya_pitaniya[0];
    uint8_t timeout;
    uint16_t timeout_ticks;

    if (engine_running != 0u || voltage_raw >= low_limit) {
        voltage_monitor_ticks = 0u;
        g_voltage_monitor_expired = 0u;
        return;
    }

    /* Production passes the coolant index already capped to 0..38. */
    timeout = Map_J7_427_vremya_kontrolya_napryazheniya[coolant_index];
    timeout_ticks = (uint16_t)timeout * 50u;
    if (voltage_monitor_ticks < timeout_ticks) {
        ++voltage_monitor_ticks;
    }
    if (voltage_monitor_ticks >= timeout_ticks) {
        g_voltage_monitor_expired = 1u;
    }
}

static uint8_t diagnostic_delay_elapsed(OPENJ7_XDATA uint8_t *counter,
    uint8_t threshold)
{
    /* Эти задержки насыщаются. Счётчики VSS и ADC03 имеют другой контракт. */
    uint8_t count = *counter;
    if (count != 0xFFu) {
        *counter = ++count;
    }
    return count >= threshold;
}

void Diagnostics_Update_Actuator_Monitors(uint8_t voltage_code,
    uint8_t engine_running, uint8_t tick_20ms)
{
    uint8_t configuration;
    uint8_t pump_status;

    if (tick_20ms == 0u) {
        return;
    }
    knock_diagnostic_pending = 1u;
    g_diagnostic_second_tick = 0u;
#if defined(ROTARY_ENGINE)
    /* Для резервирования форсунок состояние DA10 требуется раньше
     * секундного окна остальных исполнительных механизмов. */
    HAL_DA10_Read_Diagnostics();
#endif
    /* code_5617..565E: RPM_RT/GBC_RT — Q4-координаты, не сырой ADC.
     * Сброс условий выполняется каждые 20 мс; F8C0 растёт раз в секунду.
     * При уже активном отказе только движение снимает защёлку. */
    if (Sensors_CTP_Has_VSS_Sensor() != 0u) {
        if (g_sensor_vehicle_moving != 0u) {
            vss_diagnostic_fault = 0u;
            vss_diagnostic_seconds = 0u;
        } else if (vss_diagnostic_fault == 0u) {
            uint8_t rpm_limit = Calibration_Scalar_J7_466_nomer_rezhimnoy_tochki_po_rpm_dlya_diagnostiki_dsa[0];
            uint8_t gbc_limit = Calibration_Scalar_J7_467_nomer_rezhimnoy_tochki_po_gbc_dlya_diagnostiki_dsa[0];

            /* SWAP A сохраняет обе тетрады даже вне обычного диапазона 0..15. */
            rpm_limit = (uint8_t)((rpm_limit << 4) | (rpm_limit >> 4));
            gbc_limit = (uint8_t)((gbc_limit << 4) | (gbc_limit >> 4));
            if (Calibration_Rpm_Runtime(g_sensor_rpm_raw)
                    <= rpm_limit || g_gtc_gbc_coordinate <= gbc_limit) {
                vss_diagnostic_seconds = 0u;
            } else if (actuator_monitor_subticks == 49u) {
                ++vss_diagnostic_seconds;
                if (vss_diagnostic_seconds
                        == Calibration_Scalar_J7_468_vremya_dlya_diagnostiki_dsa[0]) {
                    vss_diagnostic_fault = 1u;
                }
            }
        }
    }
    if (++actuator_monitor_subticks < 50u) {
        return;
    }
    actuator_monitor_subticks = 0u;
    g_diagnostic_second_tick = 1u;

    /* code_410B: RAM_22.5 снимается после шестидесяти секундных событий. */
    if (g_hal_processor_reset != 0u) {
        --g_hal_processor_reset;
    }

#if !defined(ROTARY_ENGINE)
    HAL_DA10_Read_Diagnostics();
#endif
    configuration = ((Calibration_Map_Ptr)
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS)[0];
    g_diagnostic_actuator_flags &= 0xF0u;

    if ((configuration & 0x01u) == 0u) {
        if (voltage_code <= Calibration_Scalar_J7_477_porog_napr_dlya_zapreta_diagn_rkhkh[0]
                || engine_running == 0u
                || HAL_Idle_Stepper_Fault_Inputs() == 0x03u) {
            idle_monitor_seconds = 0u;
            g_diagnostic_actuator_flags &= (uint8_t)~0x10u;
        } else if (HAL_Idle_Stepper_Take_Diagnostic_Pending() != 0u
                && diagnostic_delay_elapsed(&idle_monitor_seconds,
                    Calibration_Scalar_J7_476_period_diagnostiki_rkhkh[0])) {
            g_diagnostic_actuator_flags |= 0x10u;
        }
    }

    pump_status = (configuration & 0x04u) != 0u
        ? (uint8_t)(g_da10_diagnostic_status[1] & 0x0Cu)
        : (uint8_t)(g_da10_diagnostic_status[0] & 0xC0u);
    if (pump_status == ((configuration & 0x04u) != 0u ? 0x0Cu : 0xC0u)) {
        pump_monitor_seconds = 0u;
    } else if (diagnostic_delay_elapsed(&pump_monitor_seconds,
            Calibration_Scalar_J7_478_period_diagnostiki_rele_benzonasosa[0])) {
        if (pump_status == 0u) {
            g_diagnostic_actuator_flags |= 0x04u;
        } else if (pump_status
                == ((configuration & 0x04u) != 0u ? 0x08u : 0x20u)) {
            g_diagnostic_actuator_flags |= 0x08u;
        } else {
            g_diagnostic_actuator_flags |= 0x02u;
        }
    }

    if ((g_da10_diagnostic_status[2] & 0xC0u) == 0xC0u) {
        fan_monitor_seconds = 0u;
    } else if (diagnostic_delay_elapsed(&fan_monitor_seconds,
            Calibration_Scalar_J7_479_period_diagn_rele_ventilyatora_okhlazhdeniya[0])) {
        g_diagnostic_actuator_flags |= 0x01u;
    }

    if ((g_da10_diagnostic_status[1] & 0x03u) == 0x03u) {
        heater_monitor_seconds = 0u;
        g_diagnostic_actuator_flags &= (uint8_t)~0x20u;
    } else if (diagnostic_delay_elapsed(&heater_monitor_seconds,
            Calibration_Scalar_J7_475_period_diagnostiki_nagrevatelya_dk[0])) {
        g_diagnostic_actuator_flags |= 0x20u;
    }

}

void Diagnostics_Update_System_Voltage_Level(uint8_t voltage_code,
    uint8_t tick_20ms)
{
    uint8_t fault;

    if (tick_20ms == 0u) {
        return;
    }
    if (voltage_code < Calibration_Scalar_J7_471_minimalnoe_napryazhenie_bortovoy_seti[0]) {
        fault = 0x40u;
    } else if (voltage_code
            >= Calibration_Scalar_J7_472_maksimalnoe_napryazhenie_bortovoy_seti[0]) {
        fault = 0x80u;
    } else {
        voltage_level_ticks = 0u;
        g_diagnostic_actuator_flags &= 0x3Fu;
        return;
    }
    if ((g_diagnostic_actuator_flags & fault) == 0u
            && diagnostic_delay_elapsed(&voltage_level_ticks,
                Calibration_Scalar_J7_483_period_diagnostiki_urovnya_bort_napryazheniya[0])) {
        g_diagnostic_actuator_flags =
            (uint8_t)((g_diagnostic_actuator_flags & 0x3Fu) | fault);
        voltage_level_ticks = 0u;
    }
}

void Diagnostics_Update_Cutoff_Lamp(uint16_t f94a_value)
{
    uint8_t cutoff = Calibration_Scalar_J7_302_oboroty_blokirovki_vpryska[0];
    uint8_t turn_on =
        Calibration_Scalar_J7_303_delta_indikatsii_otsechki_lampoy_ce[0];
    uint8_t turn_off =
        Calibration_Scalar_J7_304_delta_gasheniya_lampy_ce[0];

    if ((turn_on & 0x80u) != 0u || (turn_off & 0x80u) != 0u) {
        g_diagnostic_cutoff_lamp_request = 0u;
        return;
    }
    turn_on = (uint8_t)(cutoff - turn_on);
    turn_off = (uint8_t)(cutoff - turn_off);
    if (f94a_value >= (uint16_t)turn_on * OPENJ7_LIMIT_RPM_PER_COUNT) {
        g_diagnostic_cutoff_lamp_request = 1u;
    } else if (f94a_value <= (uint16_t)turn_off * OPENJ7_LIMIT_RPM_PER_COUNT) {
        g_diagnostic_cutoff_lamp_request = 0u;
    }
}

uint8_t Diagnostics_Update_Rpm_Threshold_Lamp(uint8_t rpm_index,
    uint8_t rpm_coordinate)
{
    uint8_t turn_on;
    uint8_t turn_off;

    if (rpm_index >= Map_J7_312_porog_vklyucheniya_lampy_COUNT) {
        rpm_index = Map_J7_312_porog_vklyucheniya_lampy_COUNT - 1u;
    }
    turn_on = Map_J7_312_porog_vklyucheniya_lampy[rpm_index];
    turn_off = Map_J7_313_porog_vyklyucheniya_lampy[rpm_index];

    /* Source threshold path: включение при >= верхнего, выключение при <= нижнего. */
    if (rpm_coordinate >= turn_on) {
        g_diagnostic_lamp_request = 1u;
    } else if (rpm_coordinate <= turn_off) {
        g_diagnostic_lamp_request = 0u;
    }
    return g_diagnostic_lamp_request;
}

void Diagnostics_Init(void)
{
    /* Reset не обязан стирать XDATA: новые состояния и общий секундный
     * делитель задаются до тиков, независимо от сохранённой RAM. */
#ifndef OPENJ7_COLD_START
    knock_diagnostic_pending = 0u;
    g_stack_overflow = 0u;
    vss_diagnostic_seconds = 0u;
    vss_diagnostic_fault = 0u;
    actuator_monitor_subticks = 0u;
    g_diagnostic_second_tick = 0u;
#endif
}

uint8_t Diagnostics_Is_DTC_Active(uint16_t code)
{
    uint8_t i;

    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == code
                && g_dtc_list[i].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1u;
        }
    }
    return 0u;
}

uint8_t Diagnostics_Any_DTC_Active(void)
{
    uint8_t i;

    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code != 0u
                && g_dtc_list[i].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1u;
        }
    }
    return 0u;
}
