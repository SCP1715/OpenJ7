#include "idle.h"
#include "eeprom_store.h"

#include "calibration.h"
#include "cutoff.h"
#include "diagnostics.h"
#include "fan.h"
#include "fuel.h"
#include "gtc.h"
#include "hal.h"
#include "olt.h"
#include "sensors.h"
#include "start.h"

#define IDLE_RPM_AXIS_MAX 10200u
#define IDLE_TWAT_MAX_INDEX 0x24u
#define IDLE_ADAPTATION_LIMIT 16
#define IDLE_INTEGRAL_LIMIT 1024

volatile uint8_t g_idle_steps;
OPENJ7_XDATA volatile uint8_t g_idle_target_rpm_raw;
OPENJ7_BIT volatile g_idle_mode_active;
volatile uint8_t g_idle_psm;
OPENJ7_XDATA volatile uint8_t g_idle_etm_open_ratio;
OPENJ7_XDATA volatile uint8_t g_idle_etm_command;
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
OPENJ7_XDATA int16_t g_idle_integral_error;
#define idle_integral_error g_idle_integral_error
#else
static OPENJ7_XDATA int16_t idle_integral_error;
#endif
/* Стендам DTC и фазы нужен стек для дополнительных вызовов. */
#if defined(OPENJ7_TEST_STACK_GUARD) || defined(OPENJ7_TEST_PHASE)
#define IDLE_LOCAL_STORAGE OPENJ7_XDATA
#else
#define IDLE_LOCAL_STORAGE
#endif
static IDLE_LOCAL_STORAGE int16_t idle_previous_error;
/* Часто используемые состояния ХХ в DATA экономят обращения к DPTR. */
static IDLE_LOCAL_STORAGE int8_t idle_adaptation;
static IDLE_LOCAL_STORAGE uint8_t idle_adaptation_counter;
OPENJ7_BIT volatile g_idle_ac_active;
#if (defined(OPENJ7_ENABLE_TEST_API) && !defined(OPENJ7_TEST_STACK_GUARD)) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
static OPENJ7_BIT idle_ac_request;
static OPENJ7_BIT idle_ac_manual_mode;
#endif
static OPENJ7_BIT idle_ac_output;
static OPENJ7_BIT idle_ac_second_pending;
static OPENJ7_BIT idle_ac_idle_comp_active;
static OPENJ7_XDATA uint8_t idle_ac_input_filter;
static IDLE_LOCAL_STORAGE uint8_t idle_engine_elapsed_seconds;
static IDLE_LOCAL_STORAGE uint8_t idle_engine_elapsed_subticks;
static IDLE_LOCAL_STORAGE uint8_t idle_engine_stop_ticks;
static OPENJ7_XDATA uint8_t idle_ac_rpm_offset;
static OPENJ7_XDATA uint8_t idle_ac_throttle_delay;
static OPENJ7_XDATA uint8_t idle_ac_start_delay;
static OPENJ7_XDATA uint8_t idle_ac_off_counter;
static OPENJ7_BIT idle_engine_seen_running;
static IDLE_LOCAL_STORAGE uint8_t idle_rpm_setpoint;
static IDLE_LOCAL_STORAGE uint16_t idle_steps_filter_q8;
static OPENJ7_BIT idle_rpm_setpoint_initialized;
static OPENJ7_BIT idle_steps_filter_initialized;
static IDLE_LOCAL_STORAGE uint8_t idle_speed_ramp_counter;
static OPENJ7_BIT idle_20ms_tick_pending;
static OPENJ7_BIT idle_mode_off_pending;
static IDLE_LOCAL_STORAGE uint8_t idle_mode_off_ticks;
static IDLE_LOCAL_STORAGE uint8_t idle_decel_counter;
OPENJ7_XDATA uint8_t g_idle_voltage_coordinate;
static OPENJ7_XDATA uint16_t idle_etm_last_timer;
static OPENJ7_XDATA uint16_t idle_etm_step_elapsed;
static OPENJ7_BIT idle_etm_initialized;
/* Часто проверяемая стадия хранится в IDATA, чтобы уменьшить ROM-переходы MOVX. */
static IDLE_LOCAL_STORAGE uint8_t idle_engine_stop_stage;
#undef IDLE_LOCAL_STORAGE
static OPENJ7_XDATA uint8_t idle_engine_stop_saved_psm;
OPENJ7_XDATA uint8_t g_idle_adaptation_override;
OPENJ7_XDATA uint8_t g_idle_control_fault;
static OPENJ7_XDATA uint8_t idle_diag_batch;
static OPENJ7_XDATA uint8_t idle_diag_delay;
static OPENJ7_XDATA uint8_t idle_diag_previous_target;
static OPENJ7_XDATA uint8_t idle_diag_steady_target;
static OPENJ7_XDATA uint8_t idle_diag_filter_armed;
static OPENJ7_XDATA uint8_t idle_diag_fault_count;

static void idle_update_control_diagnostic(uint8_t regulated,
    uint8_t coolant_code, uint8_t coolant_index);

static uint8_t idle_rpm_xx_from_raw(uint16_t rpm_raw)
{
    return rpm_raw >= 509u
        ? 0xFFu : (uint8_t)((rpm_raw + 1u) >> 1);
}

static uint8_t idle_rpm_error_magnitude(uint8_t rpm_xx)
{
    uint8_t target = g_idle_target_rpm_raw;
    uint8_t error;

    if (target >= rpm_xx) {
        error = (uint8_t)(target - rpm_xx);
        return error > 127u ? 127u : error;
    }

    error = (uint8_t)(rpm_xx - target);
    return error > 128u ? 128u : error;
}

static OPENJ7_BIT idle_sample_regulator_stiffness(uint8_t rpm_q4,
    uint8_t gbc_q4, uint8_t OPENJ7_IDATA *stiffness)
{
    return Calibration_Map16_Sample(
        Map_J7_060_zhestkost_regulyatora_chastoty_vrascheniya,
        rpm_q4, gbc_q4, stiffness);
}

#define IDLE_CAPTURE_WINDOW_ADDRESS 0xFE00u
#define IDLE_CAPTURE_DUTY_MODE 15u

static int16_t idle_signed_q7_step(int16_t difference, uint8_t coefficient)
{
    uint16_t low_product = (uint16_t)(uint8_t)difference * coefficient;
    int16_t high_product = (int16_t)(int8_t)((uint16_t)difference >> 8)
        * (int16_t)coefficient;
    uint16_t upper = (uint16_t)(high_product + (int16_t)(low_product >> 8));

    /* Знаковый старший байт сохраняет округление к минус бесконечности;
     * сдвиг unsigned воспроизводит исходное переполнение в 16 битах. */
    return (int16_t)((uint16_t)(upper << 1) | ((low_product >> 7) & 1u));
}

static uint8_t idle_momentary_target(uint8_t fallback)
{
    uint32_t airflow_product;
    uint8_t airflow;
    uint8_t index;
    uint8_t target;

    if (Sensors_CTP_Momentary_Idle_Enabled() == 0u) {
        return fallback;
    }
    /* Вход ASM UGB_to_USSM — кг/ч. Здесь он оценивается из GBC и RPM;
     * TODO: Stage 4 — сверить масштаб F808 и формулу UGB на Software Bench. */
    airflow_product = (uint32_t)g_fuel_derived_fill * g_sensor_rpm_raw * 3UL;
    if (airflow_product >= 0x0061A800UL) {
        airflow = Calibration_Scalar_J7_065_maksimalnyy_raskhod_vozdukha[0];
    } else {
        /* До деления product < 256*25000, поэтому результат — байт. */
        airflow = (uint8_t)(airflow_product / 25000UL);
        if (airflow < Calibration_Scalar_J7_055_minimalnyy_raskhod_vozdukha[0]) {
            airflow = Calibration_Scalar_J7_055_minimalnyy_raskhod_vozdukha[0];
        } else if (airflow > Calibration_Scalar_J7_065_maksimalnyy_raskhod_vozdukha[0]) {
            airflow = Calibration_Scalar_J7_065_maksimalnyy_raskhod_vozdukha[0];
        }
    }
    index = (uint8_t)(airflow >> 3);
    if (index >= Map_J7_360_pryamaya_kharakteristika_rkhkh_COUNT) {
        index = Map_J7_360_pryamaya_kharakteristika_rkhkh_COUNT - 1u;
    }
    if (g_olt_capture_mode == IDLE_CAPTURE_DUTY_MODE) {
        target = *((volatile OPENJ7_XDATA uint8_t *)
            (IDLE_CAPTURE_WINDOW_ADDRESS + index));
    } else {
        target = Map_J7_360_pryamaya_kharakteristika_rkhkh[index];
    }
    return target > Calibration_Idle_Max_Steps[0]
        ? Calibration_Idle_Max_Steps[0] : target;
}

static void idle_update_etm(uint8_t requested_steps, uint8_t tick_pending)
{
    uint16_t now = HAL_Timer2_Get();
    uint16_t delta = (uint16_t)(now - idle_etm_last_timer);
    uint8_t difference;
    uint8_t speed_index;
    uint8_t interval_ms;
    uint8_t desired_ratio;
    uint8_t voltage_index;
    uint8_t multiplier;
    int16_t corrected;
    uint16_t product;
    uint8_t max_delta;

    idle_etm_last_timer = now;
    if (idle_etm_initialized == 0u) {
        g_idle_psm = requested_steps;
        idle_etm_initialized = 1u;
        idle_etm_step_elapsed = 0u;
    } else {
        if (idle_etm_step_elapsed <= (uint16_t)(0xFFFFu - delta)) {
            idle_etm_step_elapsed = (uint16_t)(idle_etm_step_elapsed + delta);
        } else {
            idle_etm_step_elapsed = 0xFFFFu;
        }
        difference = g_idle_psm > requested_steps
            ? (uint8_t)(g_idle_psm - requested_steps)
            : (uint8_t)(requested_steps - g_idle_psm);
        speed_index = difference;
        if (speed_index > Calibration_Scalar_J7_362_kolichestvo_shagov_razgona_ostanovki[0]) {
            speed_index = Calibration_Scalar_J7_362_kolichestvo_shagov_razgona_ostanovki[0];
        }
        if (speed_index >= Map_J7_361_dinamika_razgona_rkhkh_COUNT) {
            speed_index = Map_J7_361_dinamika_razgona_rkhkh_COUNT - 1u;
        }
        interval_ms = Map_J7_361_dinamika_razgona_rkhkh[speed_index];
        if (idle_etm_step_elapsed >= (uint16_t)interval_ms * 167u) {
            idle_etm_step_elapsed = (uint16_t)(idle_etm_step_elapsed
                - (uint16_t)interval_ms * 167u);
            if (g_idle_psm < requested_steps) {
                ++g_idle_psm;
                HAL_Idle_Stepper_Advance(
                    Calibration_Scalar_J7_363_napravlenie_dvizheniya_rkhkh[0]);
            } else if (g_idle_psm > requested_steps) {
                --g_idle_psm;
                HAL_Idle_Stepper_Advance((uint8_t)(
                    Calibration_Scalar_J7_363_napravlenie_dvizheniya_rkhkh[0]
                    + 2u));
            }
        }
    }

    if (tick_pending != 0u) {
        speed_index = (uint8_t)((g_idle_psm + 8u) >> 4);
        if (speed_index >= Map_J7_356_kharakteristika_upravleniya_COUNT) {
            speed_index = Map_J7_356_kharakteristika_upravleniya_COUNT - 1u;
        }
        desired_ratio = Map_J7_356_kharakteristika_upravleniya[speed_index];
        max_delta = Calibration_Scalar_J7_359_maksimalnaya_skorost_zakrytiya[0];
        if (g_idle_etm_open_ratio < desired_ratio) {
            difference = (uint8_t)(desired_ratio - g_idle_etm_open_ratio);
            g_idle_etm_open_ratio = (uint8_t)(g_idle_etm_open_ratio
                + (difference > max_delta ? max_delta : difference));
        } else if (g_idle_etm_open_ratio > desired_ratio) {
            difference = (uint8_t)(g_idle_etm_open_ratio - desired_ratio);
            g_idle_etm_open_ratio = (uint8_t)(g_idle_etm_open_ratio
                - (difference > max_delta ? max_delta : difference));
        }
    }

    voltage_index = (uint8_t)(g_idle_voltage_coordinate >> 4);
    multiplier = Map_J7_357_multiplikativnaya_korrektsiya_po_napryazheniyu[
        voltage_index];
    product = (uint16_t)g_idle_etm_open_ratio * multiplier;
    corrected = (int16_t)(product >> 8)
        + Map_J7_358_additivnaya_korrektsiya_po_napryazheniyu[
            voltage_index];
    if (corrected < 0) {
        corrected = 0;
    } else if (corrected > 0xFF) {
        corrected = 0xFF;
    }
    g_idle_etm_command = (uint8_t)corrected;
}

void Idle_Set_Mode_Active(uint8_t active)
{
    if (active != 0u) {
        g_idle_mode_active = 1u;
        idle_mode_off_pending = 0u;
        idle_mode_off_ticks = 0u;
    } else if (g_idle_mode_active != 0u
            && idle_mode_off_pending == 0u) {
        idle_mode_off_pending = 1u;
        idle_mode_off_ticks = 0u;
    }
}

void Idle_Apply_Fan_Step_Offset(uint8_t offset)
{
    g_idle_steps = (uint8_t)(g_idle_steps + offset);
    idle_steps_filter_q8 = (uint16_t)(g_idle_steps << 8);
    idle_steps_filter_initialized = 1u;
    idle_adaptation = 0;
    idle_adaptation_counter = 0u;
}

void Idle_Init(void)
{
#ifndef OPENJ7_COLD_START
    g_idle_steps = 0u;
    g_idle_target_rpm_raw = 0u;
    g_idle_mode_active = 0u;
    idle_integral_error = 0;
    idle_previous_error = 0;
    idle_adaptation = 0;
    idle_adaptation_counter = 0u;
    g_idle_ac_active = 0u;
#endif
#if (defined(OPENJ7_ENABLE_TEST_API) && !defined(OPENJ7_TEST_STACK_GUARD)) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
#ifndef OPENJ7_COLD_START
    idle_ac_request = 0u;
    idle_ac_manual_mode = 0u;
#endif
#endif
#ifndef OPENJ7_COLD_START
    idle_ac_output = 0u;
    idle_ac_second_pending = 0u;
    idle_ac_idle_comp_active = 0u;
    idle_ac_input_filter = 0u;
    idle_ac_rpm_offset = 0u;
    idle_ac_throttle_delay = 0u;
    idle_ac_start_delay = 0u;
    idle_ac_off_counter = 0u;
    idle_engine_elapsed_seconds = 0u;
    idle_engine_elapsed_subticks = 0u;
    idle_engine_stop_ticks = 0u;
    idle_engine_seen_running = 0u;
    idle_rpm_setpoint = 0u;
    idle_steps_filter_q8 = 0u;
    idle_rpm_setpoint_initialized = 0u;
    idle_steps_filter_initialized = 0u;
    idle_speed_ramp_counter = 0u;
    idle_20ms_tick_pending = 0u;
    idle_mode_off_pending = 0u;
    idle_mode_off_ticks = 0u;
    idle_decel_counter = 0u;
    g_idle_psm = 0u;
    g_idle_etm_open_ratio = 0u;
    g_idle_etm_command = 0u;
    g_idle_voltage_coordinate = 0u;
#endif
    idle_etm_last_timer = HAL_Timer2_Get();
#ifndef OPENJ7_COLD_START
    idle_etm_step_elapsed = 0u;
    idle_etm_initialized = 0u;
    idle_engine_stop_stage = 0u;
    idle_engine_stop_saved_psm = 0u;
    g_idle_adaptation_override = 0u;
    g_idle_control_fault = 0u;
    idle_diag_batch = 0u;
    idle_diag_delay = 0u;
    idle_diag_previous_target = 0u;
    idle_diag_steady_target = 0u;
    idle_diag_filter_armed = 0u;
    idle_diag_fault_count = 0u;
#endif
}

void Idle_Begin_Engine_Stop_Synchronization(void)
{
    idle_engine_elapsed_seconds = 0u;
    idle_engine_elapsed_subticks = 0u;
    /* `F87C` шагает на каждом 20-мс событии; этот проход уже засчитан. */
    idle_engine_stop_ticks = 1u;
    idle_engine_seen_running = 1u;
    idle_engine_stop_stage = 1u;
}

void Idle_Cancel_Engine_Stop_Synchronization(void)
{
    if (idle_engine_stop_stage >= 2u) {
        return;
    }
    idle_engine_stop_stage = 0u;
    idle_engine_elapsed_seconds = 0u;
    idle_engine_elapsed_subticks = 0u;
    idle_engine_stop_ticks = 0u;
    idle_engine_seen_running = 0u;
}

static void idle_abort_engine_stop(void)
{
    HAL_Powerdown_Abort_To_Run();
    g_start_starter_on_ticks = 0u;
    g_start_rpm_dwell_ticks = 0u;
    g_start_starter_active = 1u;
    g_state_2a3 = 1u;
    g_sensor_poweroff_pending = 0u;
    idle_engine_stop_stage = 0u;
    idle_engine_seen_running = 0u;
}

static uint8_t idle_powerdown_voltage_recovered(void)
{
    uint8_t voltage = Sensor_Read_Voltage();

    return (uint8_t)(g_sensor_voltage_valid != 0u
        && voltage
            >= Calibration_Scalar_J7_426_napryazhenie_otklyucheniya_pitaniya[0]);
}

void Idle_Service_Engine_Stop_Synchronization(uint8_t coolant_twat_index)
{
    if (idle_engine_stop_stage == 0u) {
        return;
    }
    if (idle_engine_stop_stage == 4u) {
        if (idle_powerdown_voltage_recovered() != 0u) {
            /* code_4231/429F возвращает управление к началу RESET_0 при росте питания. */
            HAL_Watchdog_Request_Clean_Reset();
        }
        if (g_sensor_poweroff_pending == 0u) {
            idle_abort_engine_stop();
            return;
        }
        if (idle_engine_stop_ticks
                < Calibration_Scalar_J7_430_vremya_zaderzhki_otklyucheniya_pitaniya[0]) {
            return;
        }

        /* Отложенная запись идёт до финального ожидания, но отказ I2C
         * не блокирует выключение ЭБУ. */
        if (g_eeprom_store_error == 0u && EEPROMStore_Is_Busy()) {
            return;
        }
        HAL_Powerdown_Store_Checksum(g_start_run_elapsed_seconds);
        if (idle_powerdown_voltage_recovered() != 0u) {
            HAL_Watchdog_Request_Clean_Reset();
        }
        HAL_Powerdown_Begin_Final_Wait();
        idle_engine_stop_ticks = 0u;
        {
            /* В RESET_0 счётчик F804 набирает 50 циклов перед INC F87C. */
            uint8_t sample_ticks = 50u;

            for (;;) {
                HAL_Powerdown_Delay_Sample_Interval();
                if (idle_powerdown_voltage_recovered() != 0u) {
                    /* code_429F уходит в повторную инициализацию при восстановлении питания. */
                    HAL_Watchdog_Request_Clean_Reset();
                }
                if (--sample_ticks == 0u) {
                    sample_ticks = 50u;
                    ++idle_engine_stop_ticks;
                    if (idle_engine_stop_ticks
                            >= Map_J7_427_vremya_kontrolya_napryazheniya[
                                coolant_twat_index]) {
                        break;
                    }
                }
                HAL_Watchdog_Feed();
            }
        }
        HAL_Powerdown_Enter_Final();
        return;
    }
    if (idle_engine_stop_stage == 1u) {
        if (idle_engine_stop_ticks
                < Calibration_Scalar_J7_453_vremya_analiza_sostoyaniya_klyucha_zazhiganiya[0]) {
            return;
        }
        /* ENG_STOP выполняется до code_AC0E; сохраняем текущий PSM. */
        HAL_DA10_Stop_Engine_Outputs();
        Sensors_Reset_RPM_State();
        idle_engine_stop_ticks = 0u;
        HAL_DA10_Apply_Engine_Stop_Output_State();
        idle_engine_stop_saved_psm = g_idle_psm;
        /* code_AC0E: PSM := ID 368 + 20, затем USSM := 0. */
        g_idle_psm = (uint8_t)(
            Calibration_Scalar_J7_368_maksimalnoe_polozhenie_rkhkh_dlya_sinkhronizatsii[0]
            + 0x14u);
        g_idle_steps = 0u;
        idle_etm_step_elapsed = 0u;
        idle_etm_initialized = 1u;
        idle_engine_stop_stage = 2u;
    }

    HAL_Idle_Stepper_Set_Enabled(1u);
    if (idle_engine_stop_stage == 2u) {
        uint8_t voltage_recovered;

        idle_update_etm(g_idle_steps, 0u);
        voltage_recovered = idle_powerdown_voltage_recovered();

        if (voltage_recovered != 0u || g_idle_psm == 0u) {
            /* code_AC64 восстанавливает PSM и возвращает USSM к карте 017. */
            g_idle_psm = idle_engine_stop_saved_psm;
            g_idle_steps = Map_J7_017_polozhenie_rkhkh_pri_puske[
                coolant_twat_index];
            idle_etm_step_elapsed = 0u;
            idle_engine_stop_stage = 3u;
            if (voltage_recovered != 0u
                    || g_sensor_poweroff_pending == 0u) {
                HAL_Idle_Stepper_Set_Enabled(0u);
                idle_abort_engine_stop();
                return;
            }
        } else {
            HAL_Watchdog_Feed();
            return;
        }
    }

    if (idle_engine_stop_stage == 3u) {
        uint8_t voltage_recovered;

        idle_update_etm(g_idle_steps, 0u);
        voltage_recovered = idle_powerdown_voltage_recovered();
        if (voltage_recovered != 0u || g_sensor_poweroff_pending == 0u) {
            HAL_Idle_Stepper_Set_Enabled(0u);
            idle_abort_engine_stop();
            return;
        }
    }

    if (idle_engine_stop_stage == 3u && g_idle_psm == g_idle_steps) {
        idle_engine_stop_stage = 4u;
        HAL_Idle_Stepper_Set_Enabled(0u);
    }
    if (idle_engine_stop_stage == 3u) {
        HAL_Watchdog_Feed();
    }
}

#if (defined(OPENJ7_ENABLE_TEST_API) && !defined(OPENJ7_TEST_STACK_GUARD)) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
void Idle_Set_AC_Active(uint8_t active)
{
    idle_ac_manual_mode = 1u;
    idle_ac_request = active != 0u ? 1u : 0u;
}

#endif

void Idle_Update_AC_Controller(uint8_t throttle_code,
    uint8_t coolant_code, uint8_t voltage_code, uint8_t speed_code)
{
    uint8_t allowed;

    /* RAM_79.2 использует прямой вход только при заданном пине платы. */
#if (defined(OPENJ7_ENABLE_TEST_API) && !defined(OPENJ7_TEST_STACK_GUARD)) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
    if (idle_ac_manual_mode != 0u) {
        allowed = idle_ac_request;
    } else
#endif
    {
        uint8_t threshold;
        uint8_t input_bit = Sensor_Read_AC_Request_Filter_Bit();

        idle_ac_input_filter = (uint8_t)((idle_ac_input_filter << 1)
            | input_bit);
        allowed = (idle_ac_input_filter == 0u
            || (idle_ac_input_filter != 0xFFu && g_idle_ac_active != 0u))
            ? 1u : 0u;
        if (allowed != 0u
                && (voltage_code
                        >= Calibration_Scalar_J7_431_napryazhenie_otklyucheniya_nagruzok_pri_otkaze_rr[0]
                    || coolant_code >= (g_idle_ac_active != 0u
                        ? Calibration_Scalar_J7_419_temperatura_prinuditelnogo_otklyucheniya_konditsionera[0]
                        : Calibration_Scalar_J7_418_temperatura_zapreta_vklyucheniya_konditsionera[0])
                    || idle_engine_elapsed_seconds
                        < Calibration_Scalar_J7_414_zaderzhka_vklyucheniya_posle_puska_dvigatelya[0])) {
            allowed = 0u;
        }
        if (allowed != 0u) {
            threshold = g_idle_ac_active != 0u
                ? Calibration_Scalar_J7_416_granitsa_otklyucheniya_po_drosselyu[0]
                : Calibration_Scalar_J7_417_granitsa_vklyucheniya_po_drosselyu[0];
            if (throttle_code < threshold) {
                idle_ac_throttle_delay = 0u;
            } else {
                if (idle_ac_throttle_delay
                        < Calibration_Scalar_J7_415_zaderzhka_otklyucheniya_konditsionera[0]) {
                    ++idle_ac_throttle_delay;
                }
                if (idle_ac_throttle_delay
                        >= Calibration_Scalar_J7_415_zaderzhka_otklyucheniya_konditsionera[0]) {
                    allowed = 0u;
                }
            }
        }
    }

    if (allowed != 0u) {
        if (idle_ac_output == 0u) {
            idle_ac_throttle_delay = 0u;
            idle_ac_off_counter = 0u;
            if (g_idle_mode_active != 0u) {
                if (idle_ac_start_delay == 0u) {
                    idle_ac_idle_comp_active = 1u;
                    idle_ac_rpm_offset =
                        Calibration_Scalar_J7_406_nachalnoe_smeschenie_oborotov_pri_vklyuchenii_konditsionera[0];
                    idle_adaptation = 0;
                    idle_adaptation_counter = 0u;
                }
                if (idle_ac_start_delay != 0xFFu) {
                    ++idle_ac_start_delay;
                }
                if (idle_ac_start_delay
                        < Calibration_Scalar_J7_413_zaderzhka_adaptatsii_khkh_pri_vkl_konditsionera[0]) {
                    idle_ac_second_pending = 0u;
                    return;
                }
            } else if (speed_code
                    < Calibration_Scalar_J7_422_skorost_vozobnovleniya_konditsionirovaniya[0]) {
                idle_ac_second_pending = 0u;
                return;
            }
            idle_ac_start_delay = 0u;
            idle_ac_output = 1u;
            g_idle_ac_active = 1u;
        }
    } else if (idle_ac_output != 0u || g_idle_ac_active != 0u) {
        idle_ac_output = 0u;
        idle_ac_start_delay = 0u;
        idle_ac_rpm_offset = 0u;
        idle_ac_idle_comp_active = 0u;
        if (speed_code
                >= Calibration_Scalar_J7_420_skorost_prinuditelnogo_otklyucheniya_konditsionera[0]) {
            g_idle_ac_active = 0u;
            idle_ac_off_counter = 0u;
        } else if (idle_ac_second_pending != 0u) {
            if (idle_ac_off_counter != 0xFFu) {
                ++idle_ac_off_counter;
            }
            if (idle_ac_off_counter
                    >= Calibration_Scalar_J7_421_maksimalnoe_vremya_nepreryvnoy_raboty_konditsionera[0]) {
                g_idle_ac_active = 0u;
                idle_ac_off_counter = 0u;
            }
        }
    } else {
        idle_ac_off_counter = 0u;
    }
    idle_ac_second_pending = 0u;
}

void Idle_Notify_20ms_Tick(uint8_t engine_running)
{
    idle_20ms_tick_pending = 1u;
    if (idle_mode_off_pending != 0u) {
        uint8_t delay = Calibration_Scalar_J7_082_vremya_perekhoda_s_khkh_na_rabochie_rezhimy[0];

        if (idle_mode_off_ticks < delay) {
            ++idle_mode_off_ticks;
        }
        if (idle_mode_off_ticks >= delay) {
            idle_mode_off_pending = 0u;
            idle_mode_off_ticks = 0u;
            g_idle_mode_active = 0u;
        }
    }
    if (engine_running != 0u) {
        idle_engine_seen_running = 1u;
    }
    if (idle_engine_stop_stage == 1u || idle_engine_stop_stage == 4u) {
        ++idle_engine_stop_ticks;
    }
    if (idle_engine_seen_running == 0u
            || idle_engine_elapsed_seconds == 0xFFu) {
        return;
    }
    ++idle_engine_elapsed_subticks;
    if (idle_engine_elapsed_subticks >= 50u) {
        idle_engine_elapsed_subticks = 0u;
        if (idle_engine_elapsed_seconds != 0xFFu) {
            ++idle_engine_elapsed_seconds;
        }
        if (g_idle_ac_active != 0u) {
            uint8_t minimum =
                Calibration_Scalar_J7_407_minimalnoe_smeschenie_oborotov_pri_konditsionirovanii[0];
            uint8_t step =
                Calibration_Scalar_J7_408_shag_umensheniya_ustavki_oborotov_pri_konditsionirovanii[0];

            /* code_40E5 выполняется при F804 == 0x32, то есть раз в секунду. */
            idle_ac_rpm_offset = idle_ac_rpm_offset > step
                ? (uint8_t)(idle_ac_rpm_offset - step) : 0u;
            if (idle_ac_rpm_offset < minimum) {
                idle_ac_rpm_offset = minimum;
            }
            idle_ac_second_pending = 1u;
        }
    }
}

static void idle_update_decel_position(uint8_t coolant_index,
    uint8_t tick_pending)
{
    uint8_t rpm_index;
    uint8_t speed_index;
    uint8_t period;
    uint8_t minimum;
    uint8_t correction;
    uint8_t maximum = Calibration_Idle_Max_Steps[0];

    if (tick_pending == 0u) {
        return;
    }
    if (g_fuel_cut_active == 0u) {
        idle_decel_counter = 0u;
        return;
    }

    rpm_index = Calibration_Rpm_Runtime32(g_sensor_rpm_raw);
    correction = Map_J7_052_korrektsiya_po_oborotam[rpm_index];
    minimum = Map_J7_051_minimalnoe_polozhenie_rkhkh[coolant_index];
    minimum = minimum > correction ? (uint8_t)(minimum - correction) : 0u;
    speed_index = Sensors_Get_VSS_Speed_Index();
    period = Map_J7_053_period_umensheniya_ustavki_rkhkh[speed_index];
    if (period == 0u) {
        period = 1u;
    }
    ++idle_decel_counter;
    if (idle_decel_counter < period) {
        return;
    }
    idle_decel_counter = 0u;
    if (g_idle_steps > minimum && g_idle_steps <= maximum) {
        --g_idle_steps;
    } else if (g_idle_steps > maximum) {
        g_idle_steps = maximum;
    }
}

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
int16_t Idle_Get_Integral_Error(void)
{
    return idle_integral_error;
}
#endif

void Idle_Calculate(void)
{
    uint8_t rpm_q4;
    uint8_t throttle_q4;
    uint8_t coolant_index;
    uint8_t base_steps;
    uint8_t coolant_addition;
    uint8_t maximum_steps;
    uint8_t minimum_steps;
    uint8_t p_index;
    uint8_t p_coefficient;
    uint8_t d_coefficient;
    uint8_t stiffness;
    uint8_t adaptation_period;
    uint8_t adaptation_error_limit;
    uint8_t adaptation_delay;
    uint8_t coolant_code;
    uint8_t temp_bucket;
    uint8_t elapsed_index;
    uint8_t speed_index;
    uint8_t filter_coefficient;
    uint8_t tick_pending = idle_20ms_tick_pending;
    uint8_t diagnostic_regulated = 0u;
    uint8_t rpm_error_magnitude;
    uint16_t throttle_scaled;
    uint16_t target_steps;
    uint16_t target_rpm;
    uint16_t actual_rpm;
    int16_t error_rpm;
    int16_t error_units;
    int16_t derivative_units;
    int16_t p_term;
    int16_t i_term;
    int16_t d_term;
    int16_t output;
    int16_t stable_error;
    uint16_t filter_delta;
    uint16_t filter_step;

    idle_20ms_tick_pending = 0u;

    rpm_q4 = Calibration_Rpm_Runtime(g_sensor_rpm_raw);
    coolant_code = Sensor_Get_Coolant_Temperature_Code();
    throttle_scaled = (uint16_t)g_sensor_throttle_raw * 100u;
    throttle_q4 = (uint8_t)((throttle_scaled + (throttle_scaled >> 8) + 1u)
        >> 8);
    if (!Calibration_Throttle_Quantize(throttle_q4, &throttle_q4)) {
        return;
    }
    coolant_index = (uint8_t)((coolant_code + 3u) / 5u);
    if (coolant_index > IDLE_TWAT_MAX_INDEX) {
        coolant_index = IDLE_TWAT_MAX_INDEX;
    }
    if (!Calibration_Map16_Sample(Map_Idle_Desired_Steps_16x16,
            rpm_q4, throttle_q4, &base_steps)) {
        return;
    }

    speed_index = Sensors_Get_VSS_Speed_Index();
    idle_update_decel_position(coolant_index, tick_pending);
    idle_20ms_tick_pending = 0u;

    g_idle_target_rpm_raw =
        Map_J7_040_zhelaemye_oboroty_khkh[coolant_index];
    elapsed_index = idle_engine_elapsed_seconds;
    target_rpm = (uint16_t)g_idle_target_rpm_raw
        + Map_J7_042_smeschenie_oborotov_khkh_po_vremeni[elapsed_index];
    if (g_idle_ac_active != 0u) {
        target_rpm += idle_ac_rpm_offset;
    }
    p_index = (uint8_t)Start_Get_State();
    if (p_index == OPENJ7_START_RUN || p_index == OPENJ7_START_WARMUP) {
        target_rpm +=
            Calibration_Scalar_J7_027_smeschenie_oborotov_khkh_posle_puska[0];
    }
    if (g_sensor_vehicle_moving != 0u) {
        int16_t adjusted_rpm = (int16_t)target_rpm
            + Map_J7_041_smeschenie_oborotov_khkh_v_dvizhenii[
                coolant_index];

        target_rpm = adjusted_rpm < 0 ? 0u : (uint16_t)adjusted_rpm;
    }
    if (target_rpm > 0xFFu) {
        target_rpm = 0xFFu;
    }
    elapsed_index = (uint8_t)target_rpm;
    idle_diag_steady_target = elapsed_index;
    if (g_sensor_vehicle_moving == 0u) {
        idle_rpm_setpoint = elapsed_index;
        idle_rpm_setpoint_initialized = 1u;
        idle_speed_ramp_counter = 0u;
        target_rpm = elapsed_index;
    } else {
        if (idle_rpm_setpoint_initialized == 0u) {
            idle_rpm_setpoint = elapsed_index;
            idle_rpm_setpoint_initialized = 1u;
        }
        if (tick_pending != 0u) {
            p_index = idle_rpm_setpoint;
            if (p_index != elapsed_index) {
                adaptation_period = p_index > elapsed_index
                    ? Map_J7_058_shag_umensheniya_ustavki_oborotov_1[
                        speed_index]
                    : Map_J7_059_shag_umensheniya_ustavki_oborotov_2[
                        speed_index];
                ++idle_speed_ramp_counter;
                if (adaptation_period == 0u
                        || idle_speed_ramp_counter >= adaptation_period) {
                    idle_speed_ramp_counter = 0u;
                    if (p_index > elapsed_index) {
                        --idle_rpm_setpoint;
                    } else {
                        ++idle_rpm_setpoint;
                    }
                }
            } else {
                idle_speed_ramp_counter = 0u;
            }
        }
        target_rpm = idle_rpm_setpoint;
    }
    g_idle_target_rpm_raw = (uint8_t)target_rpm;
    coolant_addition = Map_Idle_Coolant_Correction_39[coolant_index];
    maximum_steps = Calibration_Idle_Max_Steps[0];
    if (coolant_code <= Calibration_Scalar_J7_056_temperatura_kholodnogo_puska_dlya_regulirovaniya[0]
            && Calibration_Scalar_J7_367_maksimalnoe_polozhenie_rkhkh_kholodnogo_dvigatelya[0]
                < maximum_steps) {
        maximum_steps = Calibration_Scalar_J7_367_maksimalnoe_polozhenie_rkhkh_kholodnogo_dvigatelya[0];
    }
    minimum_steps = Map_J7_051_minimalnoe_polozhenie_rkhkh[coolant_index];
    if (g_sensor_vehicle_moving != 0u) {
        if (minimum_steps
                < Calibration_Scalar_J7_365_minimalnoe_polozhenie_rkhkh_pri_dvizhenii[0]) {
            minimum_steps = Calibration_Scalar_J7_365_minimalnoe_polozhenie_rkhkh_pri_dvizhenii[0];
        }
    } else if (minimum_steps
            < Calibration_Scalar_J7_364_minimalnoe_polozhenie_rkhkh[0]) {
        minimum_steps = Calibration_Scalar_J7_364_minimalnoe_polozhenie_rkhkh[0];
    }
    target_steps = (uint16_t)base_steps + coolant_addition;
    if (g_fan_request != 0u) {
        target_steps +=
            Calibration_Scalar_J7_373_smeschenie_rkhkh_pri_vklyucheniya_ventilyatora[0];
    }
    if (idle_ac_idle_comp_active != 0u) {
        target_steps +=
            Calibration_Scalar_J7_410_smeschenie_rkhkh_pri_vklyuchenii_konditsionera[0];
        if (coolant_code
                < Calibration_Scalar_J7_412_temperatura_vklyucheniya_dopolnitelnogo_smescheniya_rkhkh[0]) {
            target_steps +=
                Calibration_Scalar_J7_411_dopolnitelnoe_smeschenie_rkhkh[0];
        }
        if (minimum_steps < Calibration_Scalar_J7_409_minimalnoe_polozhenie_rkhkh_pri_konditsionirovanii[0]) {
            minimum_steps =
                Calibration_Scalar_J7_409_minimalnoe_polozhenie_rkhkh_pri_konditsionirovanii[0];
        }
    }
    if (minimum_steps > maximum_steps) {
        minimum_steps = maximum_steps;
    }
    if (idle_adaptation >= 0) {
        target_steps += (uint8_t)idle_adaptation;
    } else if (target_steps >= (uint8_t)(-idle_adaptation)) {
        target_steps -= (uint8_t)(-idle_adaptation);
    } else {
        target_steps = 0u;
    }
    if (target_steps > maximum_steps) {
        target_steps = maximum_steps;
    }
    if (target_steps < minimum_steps) {
        target_steps = minimum_steps;
    }

    filter_coefficient = Calibration_Read_Curve(
        Map_J7_049_koeffitsient_filtra, speed_index);
    if (idle_steps_filter_initialized == 0u) {
        idle_steps_filter_q8 = (uint16_t)(target_steps << 8);
        idle_steps_filter_initialized = 1u;
    } else {
        /* Разложение сохраняет Q8-округление, не требуя 32-битного умножения. */
        throttle_scaled = (uint16_t)(target_steps << 8);
        if (throttle_scaled >= idle_steps_filter_q8) {
            filter_delta = (uint16_t)(throttle_scaled
                - idle_steps_filter_q8);
            filter_step = Calibration_Multiply_U16_Q8(
                filter_delta, filter_coefficient);
            idle_steps_filter_q8 = (uint16_t)(idle_steps_filter_q8
                + filter_step);
        } else {
            filter_delta = (uint16_t)(idle_steps_filter_q8
                - throttle_scaled);
            filter_step = Calibration_Multiply_U16_Q8(
                filter_delta, filter_coefficient);
            if ((uint8_t)((uint8_t)filter_delta * (uint16_t)filter_coefficient) != 0u) {
                ++filter_step;
            }
            idle_steps_filter_q8 = (uint16_t)(idle_steps_filter_q8
                - filter_step);
        }
        target_steps = (uint8_t)(idle_steps_filter_q8 >> 8);
    }

    if (g_idle_mode_active == 0u || Start_Is_Cranking() != 0u
            || Start_Get_State() == OPENJ7_START_RUN
            || g_fuel_cut_active != 0u || g_sensor_rpm_raw == 0u) {
        idle_integral_error = 0;
        idle_previous_error = 0;
        idle_20ms_tick_pending = 0u;
        goto idle_apply_target;
    }

    if (idle_engine_elapsed_seconds
            < Calibration_Scalar_J7_031_vremya_blokirovaniya_rezhima_khkh[0]) {
        idle_integral_error = 0;
        goto idle_apply_target;
    }
    diagnostic_regulated = 1u;

    /* Масштаб целевого кода в RPM — временная оценка до программного стенда. */
    actual_rpm = g_sensor_rpm_raw > IDLE_RPM_AXIS_MAX
        ? IDLE_RPM_AXIS_MAX : g_sensor_rpm_raw;
    error_rpm = (int16_t)((uint16_t)g_idle_target_rpm_raw * 10u)
        - (int16_t)actual_rpm;
    error_units = (int16_t)(error_rpm / 10);
    if (error_units > Calibration_Scalar_J7_057_ogranichenie_oshibki_p_regulyatora[0]) {
        error_units = Calibration_Scalar_J7_057_ogranichenie_oshibki_p_regulyatora[0];
    } else if (error_units < -(int16_t)Calibration_Scalar_J7_057_ogranichenie_oshibki_p_regulyatora[0]) {
        error_units = -(int16_t)Calibration_Scalar_J7_057_ogranichenie_oshibki_p_regulyatora[0];
    }
    derivative_units = (int16_t)(error_units - idle_previous_error);
    idle_previous_error = error_units;
    rpm_error_magnitude = idle_rpm_error_magnitude(idle_rpm_xx_from_raw(g_sensor_rpm_raw));
    if (rpm_error_magnitude
            < Calibration_Scalar_J7_063_oshibka_zapreschayuschaya_regulirovanie[0]) {
        p_term = 0;
        d_term = 0;
    } else {
        p_index = (uint8_t)(rpm_q4 >> 4);
        p_coefficient = Calibration_Read_U8(
            Map_J7_062_proportsionalnyy_koeffitsient, p_index);
        d_coefficient = Calibration_Read_U8(
            Map_J7_061_diferentsialnyy_koeffitsient, p_index);
        if (idle_sample_regulator_stiffness(rpm_q4,
                g_gtc_gbc_coordinate, &stiffness) == 0u) {
            stiffness = 0x80u;
        }
        p_term = Calibration_Signed_Q8_Step(error_units, p_coefficient);
        d_term = Calibration_Signed_Q8_Step(derivative_units, d_coefficient);
        p_term = idle_signed_q7_step(p_term, stiffness);
        d_term = idle_signed_q7_step(d_term, stiffness);
    }

    if ((error_units < 0 ? -error_units : error_units)
            < Calibration_Scalar_J7_075_otklonenie_oborotov_dlya_blokirovki_integratora[0]) {
        idle_integral_error = (int16_t)(idle_integral_error + error_units);
        if (idle_integral_error > IDLE_INTEGRAL_LIMIT) {
            idle_integral_error = IDLE_INTEGRAL_LIMIT;
        } else if (idle_integral_error < -IDLE_INTEGRAL_LIMIT) {
            idle_integral_error = -IDLE_INTEGRAL_LIMIT;
        }
    }
    i_term = (int16_t)(idle_integral_error / 64);

    stable_error = error_rpm < 0 ? (int16_t)-error_rpm : error_rpm;
    adaptation_error_limit =
        Map_J7_068_oshibka_oborotov_sbrasyvayuschaya_filtr[coolant_index];
    adaptation_delay = coolant_code <
        Calibration_Scalar_J7_056_temperatura_kholodnogo_puska_dlya_regulirovaniya[0]
        ? Calibration_Scalar_J7_067_zaderzhka_adaptatsii_rkhkh_kholodnogo_dvigatelya[0]
        : Calibration_Scalar_J7_066_zaderzhka_adaptatsii_rkhkh_goryachego_dvigatelya[0];
    if (Sensors_CTP_Idle_Adaptation_Disabled() == 0u
            && stable_error <= adaptation_error_limit
            && idle_engine_elapsed_seconds >= adaptation_delay) {
        temp_bucket = (uint8_t)(coolant_index / 7u);
        adaptation_period = Map_J7_053_period_umensheniya_ustavki_rkhkh[temp_bucket];
        if (adaptation_period == 0u) {
            adaptation_period = 1u;
        }
        ++idle_adaptation_counter;
        if (idle_adaptation_counter >= adaptation_period) {
            idle_adaptation_counter = 0u;
            if (error_rpm > 0 && idle_adaptation < IDLE_ADAPTATION_LIMIT) {
                ++idle_adaptation;
            } else if (error_rpm < 0 && idle_adaptation > -IDLE_ADAPTATION_LIMIT) {
                --idle_adaptation;
            }
        }
    } else {
        idle_adaptation_counter = 0u;
    }

    output = (int16_t)target_steps + p_term + i_term + d_term;
    if (output < minimum_steps) {
        output = minimum_steps;
    } else if (output > maximum_steps) {
        output = maximum_steps;
    }
    g_idle_steps = (uint8_t)output;
    target_steps = g_idle_steps;

idle_apply_target:
    if (tick_pending != 0u) {
        idle_update_control_diagnostic(diagnostic_regulated,
            coolant_code, coolant_index);
    }
    idle_update_etm(idle_momentary_target((uint8_t)target_steps),
        tick_pending);
    /* TODO: Stage 4 — подтвердить шкалу RPM, Q8 коэффициенты и cadence адаптации. */
}

static void idle_update_control_diagnostic(uint8_t regulated,
    uint8_t coolant_code, uint8_t coolant_index)
{
    uint8_t rpm_xx;
    uint8_t error;
    uint8_t delay;
    uint8_t next_count;

    if (g_idle_mode_active == 0u) {
        /* Выход из ХХ отдельно снимает защёлку и F986 до ADAPT_SSM. */
        g_idle_control_fault = 0u;
        idle_diag_fault_count = 0u;
    }
    /* ADAPT_SSM вызывается только для шагового РХХ; DEV_FLAGS.5
     * замораживает его состояние, а не создаёт новый исправный отсчёт. */
    if (Sensors_CTP_Momentary_Idle_Enabled() != 0u
            || g_idle_adaptation_override != 0u) {
        return;
    }
    /* RPM_XX и DELTA_RPM_XX/code_A88F: не физические RPM
     * и не временное преобразование target*10 из текущего регулятора. */
    rpm_xx = idle_rpm_xx_from_raw(g_sensor_rpm_raw);
    error = idle_rpm_error_magnitude(rpm_xx);
    /* code_AB08 сбрасывает окно, но затем тот же вызов начинает новое.
     * Сумма воздуха F854:F855 вне диагностического среза: ветка 0505
     * её не читает. Существующий контроллер адаптации здесь не изменяется. */
    if (g_sensor_vehicle_moving != 0u || regulated == 0u
            || idle_diag_previous_target != g_idle_target_rpm_raw
            || (idle_diag_filter_armed != 0u
                && error > Map_J7_068_oshibka_oborotov_sbrasyvayuschaya_filtr[coolant_index])) {
        idle_diag_previous_target = g_idle_target_rpm_raw;
        idle_diag_delay = 0u;
        idle_diag_batch = 0u;
    }
    if (g_diagnostic_second_tick != 0u && idle_diag_delay != 0xFFu) {
        ++idle_diag_delay;
    }
    if (++idle_diag_batch != 0x80u) {
        return;
    }
    idle_diag_batch = 0u;
    /* Равенство TWAT порогу — холодная ветвь (CJNE/carry). */
    delay = coolant_code <= Calibration_Scalar_J7_056_temperatura_kholodnogo_puska_dlya_regulirovaniya[0]
        ? Calibration_Scalar_J7_067_zaderzhka_adaptatsii_rkhkh_kholodnogo_dvigatelya[0]
        : Calibration_Scalar_J7_066_zaderzhka_adaptatsii_rkhkh_goryachego_dvigatelya[0];
    if (idle_diag_delay < delay) {
        return;
    }
    /* code_ABB4: 12 квалифицированных окон, а не 12 тиков по 20 мс. */
    if (coolant_code >= Calibration_Scalar_J7_212_temperatura_razresheniya_otklyucheniya_topliva[0]
            && Sensors_Get_VSS_Speed_Raw() == 0u && error >= 0x14u) {
        next_count = (uint8_t)(idle_diag_fault_count + 1u);
        if (next_count != 0u) {
            idle_diag_fault_count = next_count;
        }
        if (next_count >= 0x0Cu) {
            g_idle_control_fault = 1u;
        }
    } else {
        g_idle_control_fault = 0u;
        idle_diag_fault_count = 0u;
    }
    if (rpm_xx < idle_diag_steady_target) {
        idle_diag_filter_armed = 1u;
    }
}

#if defined(OPENJ7_TEST_DTC_MASK)
void Idle_Test_Diagnostic_Step(uint8_t regulated, uint8_t coolant_code,
    uint8_t coolant_index)
{
    idle_update_control_diagnostic(regulated, coolant_code, coolant_index);
}
#endif
