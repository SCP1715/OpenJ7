#include "sensors.h"

#include "calibration.h"
#include "calibration_data.h"
#include "diagnostics.h"
#include "fuel.h"
#include "hal.h"
#include "ignition.h"
#include "lambda.h"
#include "knock.h"
#include "olt.h"
#include "sensors_config.h"
#include "start.h"

extern OPENJ7_XDATA volatile uint16_t g_fuel_combined_fill;

#if defined(ROTARY_ENGINE)
static OPENJ7_XDATA uint16_t rotary_tooth_period;
#endif

#if defined(__SDCC)
__sfr __at (0xB4) SENSOR_PRSC;
__sfr __at (0xB8) SENSOR_IEN1;
__sfr __at (0x9A) SENSOR_IEN2;
__sfr __at (0xC0) SENSOR_IRCON0;
__sbit __at (0xBD) SENSOR_EX6;
__sbit __at (0xC5) SENSOR_IEX6;
__sfr __at (0xC1) SENSOR_CCEN;
__sfr __at (0xC6) SENSOR_CCL3;
__sfr __at (0xC7) SENSOR_CCH3;
__sfr __at (0xC8) SENSOR_T2CON;
__sfr __at (0xCC) SENSOR_T2L;
__sfr __at (0xCD) SENSOR_T2H;
__sfr __at (0xE1) SENSOR_CTCON;
__sfr __at (0xA8) SENSOR_IEN0;
__sfr __at (0xE9) SENSOR_MD0;
__sfr __at (0xEA) SENSOR_MD1;
__sfr __at (0xEB) SENSOR_MD2;
__sfr __at (0xEC) SENSOR_MD3;
__sfr __at (0xED) SENSOR_MD4;
__sfr __at (0xEE) SENSOR_MD5;
__sfr __at (0x90) SENSOR_P1;
#elif defined(__C51__)
sfr SENSOR_PRSC = 0xB4;
sfr SENSOR_IEN1 = 0xB8;
sfr SENSOR_IEN2 = 0x9A;
sfr SENSOR_IRCON0 = 0xC0;
sbit SENSOR_EX6 = SENSOR_IEN1 ^ 5;
sbit SENSOR_IEX6 = SENSOR_IRCON0 ^ 5;
sfr SENSOR_CCEN = 0xC1;
sfr SENSOR_CCL3 = 0xC6;
sfr SENSOR_CCH3 = 0xC7;
sfr SENSOR_T2CON = 0xC8;
sfr SENSOR_T2L = 0xCC;
sfr SENSOR_T2H = 0xCD;
sfr SENSOR_CTCON = 0xE1;
sfr SENSOR_IEN0 = 0xA8;
sfr SENSOR_MD0 = 0xE9;
sfr SENSOR_MD1 = 0xEA;
sfr SENSOR_MD2 = 0xEB;
sfr SENSOR_MD3 = 0xEC;
sfr SENSOR_MD4 = 0xED;
sfr SENSOR_MD5 = 0xEE;
sfr SENSOR_P1 = 0x90;
#else
#error Sensor drivers require SDCC MCS-51 or Keil C51
#endif

#define SENSOR_IEN0_EA 0x80u
#define SENSOR_IEN1_EX6 0x20u
#define SENSOR_IEN2_ECMP 0x04u
#define SENSOR_IRCON0_IEX6 0x20u
#define SENSOR_CCEN_CRANK_SOURCE 0x4Cu
#define SENSOR_TIMER2_PRESCALER 0xD5u
#define SENSOR_DPKV_TIMEOUT_TIMER1_TICKS 100u
#define SENSOR_TIMER2_CONTROL 0x85u
#define SENSOR_CAPTURE_TIMER_CONTROL 0xC3u
#define SENSOR_PHASE_SECTOR_POSITIONS 30u
#define SENSOR_PHASE_INITIAL_TOOTH 0x0Eu
#define SENSOR_PHASE_INITIAL_SECTOR 0x03u

OPENJ7_XDATA volatile uint8_t g_phase_index;
volatile uint8_t g_phase_state;
volatile uint8_t g_teeth_counter;
OPENJ7_BIT volatile g_cam_sync_valid;
OPENJ7_XDATA uint8_t g_sensor_throttle_raw;
OPENJ7_BIT g_sensor_throttle_valid;
OPENJ7_XDATA uint8_t g_sensor_throttle_adc_average;
static OPENJ7_XDATA uint16_t heater_voltage_filter_q8;
static OPENJ7_BIT heater_voltage_filter_initialized;
static OPENJ7_XDATA uint16_t map_pressure_filter_q6;
static OPENJ7_BIT map_pressure_filter_initialized;
OPENJ7_XDATA uint8_t g_sensor_map_raw;
OPENJ7_BIT g_sensor_map_valid;
OPENJ7_BIT g_sensor_voltage_valid;
OPENJ7_XDATA uint16_t g_sensor_maf_airflow;
OPENJ7_BIT g_sensor_maf_airflow_valid;
OPENJ7_XDATA uint8_t g_sensor_maf_adc_code;
OPENJ7_XDATA uint16_t g_sensor_maf_fuel_load;
OPENJ7_BIT g_sensor_maf_fuel_load_valid;
OPENJ7_XDATA uint8_t g_sensor_coolant_raw;
OPENJ7_BIT g_sensor_coolant_valid;
OPENJ7_XDATA uint8_t g_sensor_air_temp_raw;
OPENJ7_BIT g_sensor_air_temp_valid;
OPENJ7_BIT g_sensor_air_temp_selector_configured;
OPENJ7_XDATA uint8_t g_sensor_air_temp_code;
OPENJ7_XDATA uint8_t g_sensor_egt_code;
OPENJ7_BIT g_sensor_egt_valid;
OPENJ7_XDATA uint16_t g_sensor_egt_expected_q8;
OPENJ7_XDATA uint8_t g_sensor_egt_airflow_index;
OPENJ7_BIT volatile g_sensor_cam_input_configured;
OPENJ7_BIT volatile g_sensor_cam_input_valid;
static OPENJ7_BIT sensor_cam_expected_level;
static OPENJ7_BIT sensor_cam_reference_state;
OPENJ7_XDATA volatile uint16_t g_sensor_rpm_raw;
OPENJ7_XDATA volatile uint8_t g_sensor_vss_speed_q4;
OPENJ7_XDATA volatile uint8_t g_sensor_vss_rpm_index;
OPENJ7_XDATA volatile uint8_t g_sensor_vss_speed_raw;
OPENJ7_BIT volatile g_sensor_vss_valid;
OPENJ7_BIT volatile g_sensor_vehicle_moving;
OPENJ7_BIT volatile g_phase_sync_active = 0u;
OPENJ7_XDATA volatile uint8_t g_phase_sync_cylinder = 0xFFu;
OPENJ7_BIT volatile g_phase_sync_injector_cut;
OPENJ7_XDATA volatile uint16_t g_sensor_rpm_bench_input;
#if defined(OPENJ7_SOFTWARE_BENCH)
static OPENJ7_BIT sensor_bench_override_active;
static OPENJ7_XDATA uint8_t sensor_bench_throttle;
static OPENJ7_XDATA uint8_t sensor_bench_coolant;
#endif
OPENJ7_XDATA uint8_t g_sensor_afr = 0xFFu;
OPENJ7_BIT g_sensor_afr_valid;
OPENJ7_XDATA uint8_t g_sensor_knock_raw;
OPENJ7_BIT g_sensor_knock_valid;
static OPENJ7_XDATA uint8_t sensor_lambda_filtered;
static uint8_t sensor_voltage_last_code;
OPENJ7_XDATA uint8_t g_sensor_heater_voltage_code;
OPENJ7_XDATA uint8_t g_sensor_heater_voltage_coordinate;
static OPENJ7_BIT sensor_lambda_filter_initialized;
static OPENJ7_BIT sensor_lambda_ready_window;
static uint8_t sensor_lambda_ready_delay;
static uint8_t sensor_lambda_heater_seconds;
static OPENJ7_BIT sensor_lambda_ready;
OPENJ7_BIT g_sensor_lambda_narrowband_mode;
static OPENJ7_XDATA uint16_t sensor_lambda_flow_low;
static OPENJ7_XDATA uint8_t sensor_lambda_flow_high;
OPENJ7_BIT g_sensor_lambda_standard_thresholds;
OPENJ7_XDATA volatile uint8_t g_sensor_drt_phase_reference;
OPENJ7_BIT g_sensor_narrowband_lean;

static void sensor_lambda_accumulate_flow(uint16_t fill)
{
#if defined(__SDCC)
    /* Короткое сложение сохраняет перенос F8F7 без дорогого 24-битного C-кода. */
    fill;
    __asm
        mov  r6,dpl
        mov  r7,dph
        mov  dptr,#_sensor_lambda_flow_low
        movx a,@dptr
        add  a,r6
        movx @dptr,a
        inc  dptr
        movx a,@dptr
        addc a,r7
        movx @dptr,a
        jnc  001$
        mov  dptr,#_sensor_lambda_flow_high
        movx a,@dptr
        inc  a
        jz   001$
        movx @dptr,a
001$:
    __endasm;
#else
    sensor_lambda_flow_low = (uint16_t)(sensor_lambda_flow_low + fill);

    if (sensor_lambda_flow_low < fill
            && sensor_lambda_flow_high != 0xFFu) {
        ++sensor_lambda_flow_high;
    }
#endif
}

static void sensor_lambda_update_threshold_mode(uint8_t coolant_code)
{
    uint8_t airflow_threshold;
    uint8_t previous_threshold_mode;

    if (g_sensor_lambda_standard_thresholds != 0u
            || Start_Is_Active() != 0u) {
        return;
    }

    if (coolant_code
            > Calibration_Scalar_J7_438_verkhniy_porog_temperatury_ozh_dlya_tochki_rosy[0]) {
        g_sensor_lambda_standard_thresholds = 1u;
        return;
    }

    previous_threshold_mode = g_hal_saved_lambda_threshold_mode & 0x01u;
    airflow_threshold = Calibration_Scalar_J7_440_porog_2_summarnoy_massy_vozdukha_dlya_tochki_rosy[0];
    if (coolant_code
            > Calibration_Scalar_J7_437_nizhniy_porog_temperatury_ozh_dlya_tochki_rosy[0]
            && previous_threshold_mode != 0u) {
        airflow_threshold = Calibration_Scalar_J7_439_porog_1_summarnoy_massy_vozdukha_dlya_tochki_rosy[0];
    }
    if (sensor_lambda_flow_high >= airflow_threshold) {
        g_sensor_lambda_standard_thresholds = 1u;
    }
}

#define SENSOR_AVERAGE_WINDOW 32u

typedef struct {
    uint8_t samples[SENSOR_AVERAGE_WINDOW];
    uint16_t sum;
    uint8_t count;
    uint8_t position;
    uint8_t pending_sample;
} Sensor_Average_State;

static OPENJ7_XDATA Sensor_Average_State throttle_average_state;
static OPENJ7_XDATA Sensor_Average_State coolant_average_state;
static OPENJ7_XDATA uint8_t throttle_adaptation_min;
static OPENJ7_XDATA uint8_t throttle_adaptation_max;
static OPENJ7_XDATA uint8_t throttle_adaptation_offset;
static OPENJ7_XDATA uint8_t throttle_adaptation_reference;
static OPENJ7_XDATA uint8_t throttle_previous_position;
static OPENJ7_XDATA uint8_t throttle_published_position;
static OPENJ7_BIT throttle_position_initialized;
static OPENJ7_XDATA uint16_t maf_sample_sum;
static OPENJ7_XDATA uint8_t maf_sample_count;
static OPENJ7_XDATA uint16_t maf_snapshot_sum;
static OPENJ7_XDATA uint8_t maf_snapshot_count;
static OPENJ7_BIT volatile maf_snapshot_ready;
static OPENJ7_XDATA uint8_t maf_shutdown_delay_count;
OPENJ7_BIT g_sensor_poweroff_pending;

static volatile uint16_t dpkv_last_interval;
static volatile uint16_t dpkv_previous_capture;
static volatile uint8_t dpkv_update_pending;
static volatile uint16_t dpkv_previous_interval;
static OPENJ7_BIT volatile sensor_capture_gap;
static OPENJ7_BIT volatile dpkv_capture_initialized;
/* 0 — не запущен, 1 — истёк, 2..101 — тики до истечения плюс один. */
static volatile uint8_t dpkv_timeout;
#if defined(TRIGGER_60_2)
/* Диагностический автомат IEX6_0 держит отдельный предыдущий интервал.
 * Один отброшенный короткий импульс не сдвигает начало интервала. */
static OPENJ7_XDATA uint16_t crank_diag_capture;
static OPENJ7_XDATA uint16_t crank_diag_interval;
static OPENJ7_XDATA uint8_t crank_diag_phase;
static OPENJ7_XDATA uint8_t crank_diag_tooth;
static OPENJ7_XDATA uint8_t crank_diag_short;
volatile OPENJ7_XDATA uint8_t g_crank_interval_fault;
#endif
static OPENJ7_BIT volatile dpkv_gap_seen;
static uint8_t crank_tooth_in_revolution;
static uint8_t crank_revolution_index;
static OPENJ7_BIT volatile crank_fuel_event_pending;
static OPENJ7_XDATA volatile uint8_t crank_fuel_event_slot;
static OPENJ7_XDATA uint8_t phase_current_tooth;
static OPENJ7_XDATA uint8_t phase_current_sector;
static OPENJ7_XDATA uint8_t phase_next_tooth;
static OPENJ7_XDATA uint8_t phase_next_sector;
static OPENJ7_XDATA uint8_t phase_skip_next_event;
static OPENJ7_BIT maf_window_armed;
static uint16_t phase_interval_average;
static uint8_t phase_interval_samples;
static OPENJ7_XDATA uint16_t phase_interval_observation;
static uint8_t phase_position_offset;
static uint8_t phase_sync_by_misfire_enabled;
static OPENJ7_XDATA uint8_t phase_start_immediate_enabled;
static OPENJ7_XDATA uint8_t phase_idle_active;
static OPENJ7_XDATA uint8_t egt_update_divider;
static OPENJ7_XDATA volatile uint8_t vss_edge_armed;
static OPENJ7_XDATA volatile uint8_t vss_pulse_window[3];
static OPENJ7_XDATA uint8_t vss_window_tick;
static OPENJ7_XDATA uint8_t vss_last_pulse_count;

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
static OPENJ7_XDATA uint8_t smoke_throttle;
static OPENJ7_XDATA uint8_t smoke_map;
static OPENJ7_XDATA uint8_t smoke_coolant;
static OPENJ7_XDATA uint16_t smoke_crank_interval;
#endif

#if defined(TRIGGER_60_2) || defined(TRIGGER_60_PLUS_2)
static OPENJ7_CODE_CONST const uint8_t tdc_teeth[4] = {
    20u, 50u, 80u, 110u};
#else
static OPENJ7_CODE_CONST const uint8_t tdc_teeth[4] = {
    20u, 38u, 56u, 74u};
#endif

static uint8_t sensor_tdc_position(uint8_t slot)
{
    int16_t position = (int16_t)tdc_teeth[slot]
        + (int16_t)Sync_Crank_TDC_Tooth[0]
        - (int16_t)tdc_teeth[0];

    /* TODO: Stage 4 — подтвердить ширину зуба и корректность сдвига на одну
     * позицию для конкретного датчика и формирователя сигнала. */
    position = (int16_t)(position - CRANK_EDGE_SHIFT);
    position = (int16_t)(position + phase_position_offset);

    while (position < 1) {
        position = (int16_t)(position + TRIGGER_POSITIONS_PER_720);
    }
    while (position > (int16_t)TRIGGER_POSITIONS_PER_720) {
        position = (int16_t)(position - TRIGGER_POSITIONS_PER_720);
    }
    return (uint8_t)position;
}

#define sensor_read_code_byte(code_address) \
    (*((OPENJ7_CODE_CONST const uint8_t *)(code_address)))

static uint16_t map_pressure_filter_step(uint16_t difference_q6,
    uint8_t coefficient)
{
    return Calibration_Multiply_U16_Q8(difference_q6, coefficient);
}

static void sensor_align_phase_to_current_tooth(uint8_t reference_tooth)
{
    int16_t offset;
    uint8_t combined_offset;

    if (g_teeth_counter == 0u) {
        return;
    }
    offset = (int16_t)g_teeth_counter - (int16_t)reference_tooth;

    while (offset < 0) {
        offset = (int16_t)(offset + TRIGGER_POSITIONS_PER_720);
    }
    while (offset >= (int16_t)TRIGGER_POSITIONS_PER_720) {
        offset = (int16_t)(offset - TRIGGER_POSITIONS_PER_720);
    }
    combined_offset = (uint8_t)(phase_position_offset + (uint8_t)offset);
    if (combined_offset >= TRIGGER_POSITIONS_PER_720) {
        combined_offset = (uint8_t)(combined_offset
            - TRIGGER_POSITIONS_PER_720);
    }
    phase_position_offset = combined_offset;
}

static void sensor_sync_from_cam(void);
static uint8_t phase_is_synchronized(void);

static void sensor_process_crank_edge(uint16_t timer2_capture)
{
    uint8_t slot;
    uint8_t position;
    uint8_t sector;
#if !defined(TRIGGER_60_2) && !defined(TRIGGER_60_PLUS_2)
    uint8_t tooth_in_sector;
#endif
    uint8_t r7;
    uint8_t event_sector;

    if (sensor_capture_gap != 0u) {
        if (dpkv_gap_seen == 0u) {
            crank_revolution_index = 0u;
            dpkv_gap_seen = 1u;
        } else {
            crank_revolution_index ^= 1u;
        }
        crank_tooth_in_revolution = 1u;
        g_teeth_counter = (uint8_t)(
            crank_revolution_index * TRIGGER_POSITIONS_PER_REV + 1u);
        if (g_sensor_cam_input_configured != 0u) {
            uint8_t cam_level = (SENSOR_P1 & 0x04u) != 0u ? 1u : 0u;

            /* code_299: RAM_22.4 повторяет совпадение P1.2 с RAM_26.0. */
            if (cam_level == sensor_cam_expected_level) {
                sensor_cam_reference_state = 1u;
            } else {
                sensor_cam_reference_state = 0u;
                sensor_cam_expected_level = (uint8_t)!sensor_cam_expected_level;
            }
            g_sensor_cam_input_valid = sensor_cam_reference_state;
            if (sensor_cam_reference_state != 0u
                    && phase_is_synchronized() == 0u) {
                sensor_sync_from_cam();
            }
        }
        g_cam_sync_valid = g_sensor_cam_input_valid;
    } else if (dpkv_gap_seen != 0u) {
        /* Счётчик идёт по логическим позициям; физически пустые позиции
         * пропуска перескакиваются при следующем обнаруженном длинном интервале. */
        ++g_teeth_counter;
        ++crank_tooth_in_revolution;
        if (g_teeth_counter > TRIGGER_POSITIONS_PER_720) {
            g_teeth_counter = 1u;
            crank_revolution_index = 0u;
        }
        if (crank_tooth_in_revolution > TRIGGER_TOTAL_TEETH) {
            crank_tooth_in_revolution = 1u;
        }
    } else {
        return;
    }

    if (dpkv_gap_seen != 0u) {
        Start_Notify_Crank_Event();
        position = (uint8_t)(g_teeth_counter - 1u);
#if defined(TRIGGER_60_2) || defined(TRIGGER_60_PLUS_2)
        if (position >= 90u) {
            sector = 3u;
            r7 = (uint8_t)(position - 90u);
        } else if (position >= 60u) {
            sector = 2u;
            r7 = (uint8_t)(position - 60u);
        } else if (position >= 30u) {
            sector = 1u;
            r7 = (uint8_t)(position - 30u);
        } else {
            sector = 0u;
            r7 = position;
        }
#else
        sector = (uint8_t)(position
            / (TRIGGER_POSITIONS_PER_720 / 4u));
        tooth_in_sector = (uint8_t)(position
            % (TRIGGER_POSITIONS_PER_720 / 4u));
        r7 = (uint8_t)(((uint16_t)tooth_in_sector
            * SENSOR_PHASE_SECTOR_POSITIONS)
            / (TRIGGER_POSITIONS_PER_720 / 4u));
#endif
#if !defined(ROTARY_ENGINE)
        Ignition_Process_Crank_Edge(timer2_capture, dpkv_last_interval,
            position, r7, sector);
#endif
        if (phase_skip_next_event != 0u) {
            phase_skip_next_event = 0u;
        } else {
            if (r7 == phase_current_tooth) {
                if (Start_Is_Cranking() == 0u) {
                    sensor_lambda_accumulate_flow(g_fuel_combined_fill);
                }
                if (maf_window_armed != 0u) {
                    maf_snapshot_sum = maf_sample_sum;
                    maf_snapshot_count = maf_sample_count;
                    maf_snapshot_ready = 1u;
                    maf_sample_sum = 0u;
                    maf_sample_count = 0u;
                }
                event_sector = (uint8_t)(sector
                    - (phase_current_sector ^ 0x02u));
                event_sector &= 0x03u;
                crank_fuel_event_slot = event_sector;
                crank_fuel_event_pending = 1u;
                g_phase_index = event_sector;
                phase_current_tooth = phase_next_tooth;
                phase_current_sector = phase_next_sector;
                phase_skip_next_event = 1u;
                maf_window_armed = 1u;
            }
        }
        OLT_HSP_Observe_Capture(timer2_capture, r7);
        for (slot = 0u; slot < 4u; ++slot) {
            if (g_teeth_counter == sensor_tdc_position(slot)) {
                g_phase_index = slot;
            }
        }
        if (phase_skip_next_event != 0u) {
            g_phase_index = crank_fuel_event_slot;
        }
    }
}

static void sensor_observe_misfire_interval(void)
{
    phase_interval_observation = dpkv_last_interval;

    if (phase_interval_observation == 0u || sensor_capture_gap != 0u) {
        return;
    }

    if (g_phase_sync_active != 0u && phase_interval_samples >= 8u
            && phase_interval_average <= 43690u
            && phase_interval_observation > (uint16_t)(phase_interval_average
                + (phase_interval_average >> 1))) {
        /* TODO: Stage 4 — проверить причинную связь и порог на reset-трассах. */
        sensor_align_phase_to_current_tooth(sensor_tdc_position(0u));
        g_phase_index = 0u;
        g_phase_state = OPENJ7_PHASE_SYNCED_MISFIRE;
        g_phase_sync_active = 0u;
        g_phase_sync_injector_cut = 0u;
    }

    if (phase_interval_samples == 0u) {
        phase_interval_average = phase_interval_observation;
        phase_interval_samples = 1u;
    } else {
        if (phase_interval_observation >= phase_interval_average) {
            phase_interval_average = (uint16_t)(phase_interval_average
                + ((phase_interval_observation - phase_interval_average) >> 3));
        } else {
            phase_interval_average = (uint16_t)(phase_interval_average
                - ((phase_interval_average - phase_interval_observation + 7u) >> 3));
        }
        if (phase_interval_samples < 8u) {
            ++phase_interval_samples;
        }
    }
}

#if defined(OPENJ7_TEST_PHASE)
#define sensor_process_capture Sensors_Smoke_Trigger_Capture
#define SENSOR_CAPTURE_LINKAGE
#else
#define SENSOR_CAPTURE_LINKAGE static
#endif
SENSOR_CAPTURE_LINKAGE void sensor_process_capture(uint16_t captured)
{
    uint16_t current_interval;
    uint8_t extended_interval = 0u;

    sensor_capture_gap = 0u;

    if (dpkv_capture_initialized == 0u) {
        dpkv_previous_capture = captured;
        dpkv_capture_initialized = 1u;
        g_teeth_counter = 1u;
        crank_tooth_in_revolution = 1u;
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
        smoke_crank_interval = dpkv_last_interval;
#endif
        return;
    }

    current_interval = (uint16_t)(captured - dpkv_previous_capture);
    if (dpkv_previous_interval != 0u
            && dpkv_previous_interval <= 43690u
            && current_interval > (uint16_t)(dpkv_previous_interval
                + (dpkv_previous_interval >> 1))) {
        extended_interval = 1u;
    }

    if (extended_interval != 0u
            && (dpkv_gap_seen == 0u
                || crank_tooth_in_revolution >= TRIGGER_TOTAL_TEETH)) {
        sensor_capture_gap = 1u;
    }

    dpkv_previous_capture = captured;
    dpkv_last_interval = current_interval;
    dpkv_previous_interval = current_interval;
    dpkv_timeout = SENSOR_DPKV_TIMEOUT_TIMER1_TICKS + 1u;
    if (dpkv_update_pending != 0xFFu) {
        ++dpkv_update_pending;
    }
    if (sensor_capture_gap != 0u && dpkv_gap_seen == 0u) {
        HAL_Crank_Signal_Restored();
    }
    sensor_process_crank_edge(captured);
    sensor_observe_misfire_interval();
    /* Queue knock-window work here; the map walk stays in foreground. */
    Knock_Request_Cycle_Update();
#if defined(ROTARY_ENGINE)
    if (!extended_interval) {
        rotary_tooth_period = dpkv_last_interval;
    }
    if (dpkv_gap_seen && phase_skip_next_event) {
        Fuel_Rotary_Capture(rotary_tooth_period, crank_fuel_event_slot);
    }
    if (dpkv_gap_seen && !sensor_capture_gap) {
        if (crank_tooth_in_revolution == g_rotary_anchor[0]) {
            Ignition_Rotary_Capture(dpkv_previous_capture, dpkv_last_interval, 0u);
        } else if (crank_tooth_in_revolution == g_rotary_anchor[1]) {
            Ignition_Rotary_Capture(dpkv_previous_capture, dpkv_last_interval, 1u);
        }
    }
#endif
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
    smoke_crank_interval = dpkv_last_interval;
#endif
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
void Sensors_Set_Smoke_Inputs(uint8_t throttle, uint8_t map,
    uint8_t coolant, uint16_t crank_interval)
{
    smoke_throttle = throttle;
    smoke_map = map;
    smoke_coolant = coolant;
    smoke_crank_interval = crank_interval;
}

#if !defined(OPENJ7_TEST_PHASE)
void Sensors_Smoke_Trigger_Capture(uint16_t captured)
{
    sensor_process_capture(captured);
    smoke_crank_interval = dpkv_last_interval;
}
#endif
#endif

#if defined(TRIGGER_60_2)
#if defined(__SDCC)
static void sensor_int6_capture(uint16_t captured) __naked
{
    (void)captured;
    /* IEX6_0, только ветки квалификации интервалов и CC3. Вход DPTR,
     * bank 0 уже сохранён ISR. R7:R6 — захват, R3:R2 — прежний интервал,
     * R1:R0 — новый интервал. Хвостовой переход не добавляет кадр стека. */
    __asm
        mov r6,dpl
        mov r7,dph
        mov dptr,#_crank_diag_interval
        movx a,@dptr
        mov r2,a
        inc dptr
        movx a,@dptr
        mov r3,a
        mov dptr,#_crank_diag_tooth
        movx a,@dptr
        cjne a,#57,00201$
        inc a
        movx @dptr,a
        lcall 00190$
        ljmp 00189$
    00201$:
        cjne a,#58,00102$
        inc a
        movx @dptr,a
        lcall 00190$
        anl _SENSOR_CCEN,#0x3f
        orl _SENSOR_CCEN,#0x40
        ret
    00102$:
        mov dptr,#_crank_diag_capture
        movx a,@dptr
        mov r4,a
        clr c
        mov a,r6
        subb a,r4
        mov r0,a
        inc dptr
        movx a,@dptr
        mov r4,a
        mov a,r7
        subb a,r4
        mov r1,a

        ; По умолчанию R5:R4 = floor(prev/2), без изменения интервала.
        clr c
        mov a,r3
        rrc a
        mov r5,a
        mov a,r2
        rrc a
        mov r4,a
        mov dptr,#_crank_diag_phase
        movx a,@dptr
        cjne a,#4,00120$
        ljmp 00140$
    00120$:
        mov b,a
        clr c
        subb a,#2
        jnc 00121$
        mov a,b
        inc a
        movx @dptr,a
        ljmp 00186$
    00121$:
        ; code_146: удвоение прежнего интервала должно влезть в слово.
        clr c
        mov a,r2
        rlc a
        mov r4,a
        mov a,r3
        rlc a
        jc 00129$
        mov r5,a
        clr c
        mov a,r0
        subb a,r4
        mov r4,a
        mov a,r1
        subb a,r5
        mov r5,a
        mov 0xd5,c
        jnc 00123$
        clr a
        clr c
        subb a,r4
        mov r4,a
        clr a
        subb a,r5
        mov r5,a
    00123$:
        ; Сначала delta = distance - prev. Ниже prev проверяется
        ; переносом при сложении с floor(prev/2), как в code_191.
        clr c
        mov a,r4
        subb a,r2
        mov r4,a
        mov a,r5
        subb a,r3
        mov r5,a
        jc 00124$
        mov a,r3
        jnz 00125$
        clr c
        mov a,r2
        rrc a
        clr c
        subb a,r4
        clr a
        subb a,r5
        sjmp 00126$
    00125$:
        clr c
        mov a,r2
        subb a,r4
        mov a,r3
        subb a,r5
        sjmp 00126$
    00124$:
        clr c
        mov a,r3
        rrc a
        xch a,r5
        mov r3,a
        mov a,r2
        rrc a
        add a,r4
        mov a,r5
        addc a,r3
        jnc 00129$
        sjmp 00127$
    00126$:
        jc 00129$
    00127$:
        jb 0xd5,00130$
        mov a,b
        cjne a,#3,00129$
        mov a,#4
        movx @dptr,a
        mov dptr,#_crank_diag_tooth
        clr a
        movx @dptr,a
        mov dptr,#_crank_diag_short
        movx @dptr,a
        mov dptr,#_g_crank_interval_fault
        movx @dptr,a
        ljmp 00185$
    00129$:
        mov a,#2
        movx @dptr,a
        ljmp 00186$
    00130$:
        mov a,#3
        movx @dptr,a
        ljmp 00186$

    00140$:
        ; code_1F2: допускается один слишком короткий захват, затем
        ; нужен чистый интервал после первого принятого захвата.
        clr c
        mov a,r0
        subb a,r2
        mov b,a
        mov a,r1
        subb a,r3
        jnc 00142$
        xch a,r5
        mov r3,a
        mov a,r4
        add a,b
        mov a,r5
        addc a,r3
        jc 00146$
        mov dptr,#_crank_diag_short
        movx a,@dptr
        jnz 00180$
        mov a,#2
        movx @dptr,a
        sjmp 00188$
    00142$:
        mov r5,a
        mov a,r3
        jnz 00144$
        clr c
        mov a,r4
        subb a,b
        clr a
        subb a,r5
        sjmp 00145$
    00144$:
        clr c
        mov a,r2
        subb a,b
        mov a,r3
        subb a,r5
    00145$:
        jc 00180$
    00146$:
        mov dptr,#_crank_diag_short
        movx a,@dptr
        clr c
        rrc a
        movx @dptr,a
        mov dptr,#_crank_diag_tooth
        movx a,@dptr
        cjne a,#59,00147$
        clr a
        movx @dptr,a
        sjmp 00185$
    00147$:
        inc a
        movx @dptr,a
        cjne a,#57,00186$
        lcall 00190$
        lcall 00191$
        anl _SENSOR_CCEN,#0x3f
        orl _SENSOR_CCEN,#0x80
        setb 0x93
        mov a,r0
        mov r2,a
        mov a,r1
        mov r3,a
        lcall 00189$
        sjmp 00188$
    00180$:
        mov dptr,#_crank_diag_phase
        clr a
        movx @dptr,a
        mov dptr,#_g_crank_interval_fault
        inc a
        movx @dptr,a
        sjmp 00188$
    00185$:
        lcall 00190$
        sjmp 00188$
    00186$:
        lcall 00190$
        lcall 00191$
    00188$:
        mov dpl,r6
        mov dph,r7
#if defined(OPENJ7_TEST_DTC_MASK)
        ret
#elif defined(OPENJ7_TEST_PHASE)
        ljmp _Sensors_Smoke_Trigger_Capture
#else
        ljmp _sensor_process_capture
#endif
    00189$:
        mov a,r6
        add a,r2
        mov _SENSOR_CCL3,a
        mov a,r7
        addc a,r3
        mov _SENSOR_CCH3,a
        clr 0xc5
        ret
    00190$:
        mov dptr,#_crank_diag_capture
        mov a,r6
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        ret
    00191$:
        mov dptr,#_crank_diag_interval
        mov a,r0
        movx @dptr,a
        inc dptr
        mov a,r1
        movx @dptr,a
        ret
    __endasm;
}
#else
static void crank_diag_compare(uint16_t deadline)
{
    SENSOR_CCL3 = (uint8_t)deadline;
    SENSOR_CCH3 = (uint8_t)(deadline >> 8);
    SENSOR_IRCON0 &= (uint8_t)~SENSOR_IRCON0_IEX6;
}

static void sensor_int6_capture(uint16_t captured)
{
    uint16_t previous = crank_diag_interval;
    uint16_t interval = (uint16_t)(captured - crank_diag_capture);
    uint16_t half = previous >> 1;
    uint16_t difference;
    uint8_t tooth = crank_diag_tooth;

    /* code_E0: два compare в пропуске. После второго CC3 снова
     * аппаратно захватывает фронт. Планировщик получает физические зубья. */
    if (tooth == 57u || tooth == 58u) {
        crank_diag_capture = captured;
        crank_diag_tooth = (uint8_t)(tooth + 1u);
        if (tooth == 57u) {
            crank_diag_compare((uint16_t)(captured + previous));
        } else {
            SENSOR_CCEN = (uint8_t)((SENSOR_CCEN & 0x3Fu) | 0x40u);
        }
        return;
    }

    if (crank_diag_phase < 4u) {
        /* code_139..code_1DA: интервал меньше 2*prev вооружает фазу 3.
         * Для перехода 3 -> 4 следующий интервал лежит выше 2*prev. */
        if (crank_diag_phase < 2u) {
            ++crank_diag_phase;
        } else {
            tooth = crank_diag_phase;
            crank_diag_phase = 2u;
            if (previous < 0x8000u) {
                uint16_t twice = previous << 1;
                difference = interval >= twice ? interval - twice : twice - interval;
                if (difference >= (uint16_t)(previous - half)
                        && difference <= previous + (previous < 256u ? half : previous)) {
                    if (interval < twice) {
                        crank_diag_phase = 3u;
                    } else if (tooth == 3u) {
                        crank_diag_phase = 4u;
                        crank_diag_tooth = 0u;
                        crank_diag_short = 0u;
                        g_crank_interval_fault = 0u;
                    }
                }
            }
        }
        crank_diag_capture = captured;
        if (crank_diag_phase != 4u) {
            crank_diag_interval = interval;
        }
    } else if (interval < previous && (uint16_t)(previous - interval) > half) {
        if (crank_diag_short != 0u) {
            goto crank_diag_fault;
        }
        crank_diag_short = 2u;
    } else if (interval >= previous
            && (uint16_t)(interval - previous) > (previous < 256u ? half : previous)) {
crank_diag_fault:
        /* code_23B: защёлка сбрасывается только после повторного 3 -> 4. */
        g_crank_interval_fault = 1u;
        crank_diag_phase = 0u;
    } else {
        crank_diag_short >>= 1;
        crank_diag_capture = captured;
        if (tooth == 59u) {
            crank_diag_tooth = 0u;
        } else {
            crank_diag_interval = interval;
            crank_diag_tooth = (uint8_t)(tooth + 1u);
            if (tooth == 56u) {
                SENSOR_CCEN = (uint8_t)((SENSOR_CCEN & 0x3Fu) | 0x80u);
                SENSOR_P1 |= 0x08u;
                crank_diag_compare((uint16_t)(captured + interval));
            }
        }
    }
    sensor_process_capture(captured);
}
#endif
#else
#define sensor_int6_capture sensor_process_capture
#endif

#if defined(__SDCC)
void Sensors_INT6_ISR(void) __interrupt (13) __naked
{
    /* Сохраняем тот же bank-0 контекст, что пролог SDCC. Чтение пары
     * capture сразу в DPTR убирает временный word и его перекладывания.
     * Возврат сохраняет штатный rollback атомарных операций SDCC. */
    __asm
        push 0x2F
        push acc
        push b
        push dpl
        push dph
        push ar7
        push ar6
        push ar5
        push ar4
        push ar3
        push ar2
        push ar1
        push ar0
        push psw
        mov psw,#0
        mov dph,_SENSOR_CCH3
        mov dpl,_SENSOR_CCL3
#if defined(TRIGGER_60_2)
        lcall _sensor_int6_capture
#elif defined(OPENJ7_TEST_PHASE)
        lcall _Sensors_Smoke_Trigger_Capture
#else
        lcall _sensor_process_capture
#endif
        pop psw
        pop ar0
        pop ar1
        pop ar2
        pop ar3
        pop ar4
        pop ar5
        pop ar6
        pop ar7
        pop dph
        pop dpl
        pop b
        pop acc
        pop 0x2F
        ljmp sdcc_atomic_maybe_rollback
    __endasm;
}
#elif defined(__C51__)
void Sensors_INT6_ISR(void) interrupt 13
{
    uint16_t captured = (uint16_t)(((uint16_t)SENSOR_CCH3 << 8)
        | SENSOR_CCL3);

    sensor_int6_capture(captured);
}
#endif

void Sensors_Init(void)
{
    SENSOR_IEN0 &= (uint8_t)~SENSOR_IEN0_EA;
#ifndef OPENJ7_COLD_START
    throttle_average_state.sum = 0u;
    throttle_average_state.count = 0u;
    throttle_average_state.position = 0u;
    coolant_average_state.sum = 0u;
    coolant_average_state.count = 0u;
    coolant_average_state.position = 0u;
#endif
    throttle_adaptation_offset =
        Calibration_Scalar_J7_336_nachalnoe_polozhenie_dpdz[0];
    throttle_adaptation_reference = throttle_adaptation_offset;
#ifndef OPENJ7_COLD_START
    throttle_previous_position = 0u;
    throttle_published_position = 0u;
    throttle_position_initialized = 0u;
    heater_voltage_filter_q8 = 0u;
    heater_voltage_filter_initialized = 0u;
    map_pressure_filter_q6 = 0u;
    map_pressure_filter_initialized = 0u;
    sensor_lambda_filtered = 0u;
#endif
    g_sensor_afr = 0xFFu;
#ifndef OPENJ7_COLD_START
    g_sensor_afr_valid = 0u;
    g_sensor_knock_raw = 0u;
    g_sensor_knock_valid = 0u;
    sensor_lambda_filter_initialized = 0u;
    sensor_lambda_ready_window = 0u;
    sensor_lambda_ready_delay = 0u;
    sensor_lambda_heater_seconds = 0u;
    sensor_lambda_ready = 0u;
    g_sensor_lambda_narrowband_mode = 0u;
    sensor_lambda_flow_low = 0u;
    sensor_lambda_flow_high = 0u;
    g_sensor_lambda_standard_thresholds = 0u;
    g_sensor_narrowband_lean = 0u;
    g_phase_index = 0u;
#endif
    g_phase_state = OPENJ7_PHASE_UNKNOWN;
#ifndef OPENJ7_COLD_START
    g_teeth_counter = 0u;
    g_cam_sync_valid = 0u;
    g_sensor_throttle_raw = 0u;
    g_sensor_throttle_valid = 0u;
    g_sensor_throttle_adc_average = 0u;
    g_sensor_map_raw = 0u;
    g_sensor_map_valid = 0u;
    g_sensor_voltage_valid = 0u;
#endif
    sensor_voltage_last_code = 0x80u;
#ifndef OPENJ7_COLD_START
    g_sensor_heater_voltage_code = 0u;
    g_sensor_heater_voltage_coordinate = 0u;
#endif
    /* До первой выборки ось напряжения остаётся в середине. */
    injector_inputs.voltage_q4 = 0x80u;
#ifndef OPENJ7_COLD_START
    g_sensor_coolant_raw = 0u;
    g_sensor_coolant_valid = 0u;
    g_sensor_air_temp_raw = 0u;
    g_sensor_air_temp_valid = 0u;
    g_sensor_vss_speed_q4 = 0u;
    g_sensor_vss_rpm_index = 0u;
    g_sensor_vss_speed_raw = 0u;
    g_sensor_vss_valid = 0u;
    g_sensor_maf_airflow = 0u;
    g_sensor_maf_airflow_valid = 0u;
    g_sensor_maf_adc_code = 0u;
    g_sensor_maf_fuel_load = 0u;
    g_sensor_maf_fuel_load_valid = 0u;
    maf_sample_sum = 0u;
    maf_sample_count = 0u;
    maf_snapshot_sum = 0u;
    maf_snapshot_count = 0u;
    maf_snapshot_ready = 0u;
    maf_shutdown_delay_count = 0u;
    g_sensor_poweroff_pending = 0u;
    g_sensor_vehicle_moving = 0u;
    vss_edge_armed = 0u;
    vss_pulse_window[0] = 0u;
    vss_pulse_window[1] = 0u;
    vss_pulse_window[2] = 0u;
    vss_window_tick = 0u;
    vss_last_pulse_count = 0u;
#endif
#if defined(OPENJ7_ADC_SELECTOR_AIR_TEMP)
    g_sensor_air_temp_selector_configured = 1u;
#else
    g_sensor_air_temp_selector_configured = 0u;
#endif
#ifndef OPENJ7_COLD_START
    g_sensor_air_temp_code = 0u;
    g_sensor_egt_code = 0u;
    g_sensor_egt_valid = 0u;
#endif
    g_sensor_egt_expected_q8 = (uint16_t)
        Calibration_Scalar_J7_434_ozhidaemaya_temperatura_og_v_tochke_rosy[0]
        << 8;
#ifndef OPENJ7_COLD_START
    g_sensor_egt_airflow_index = 0u;
    g_sensor_cam_input_configured = 0u;
    g_sensor_cam_input_valid = 0u;
    sensor_cam_expected_level = 0u;
    sensor_cam_reference_state = 0u;
    g_sensor_drt_phase_reference = 0u;
    g_phase_sync_active = 0u;
#endif
    g_phase_sync_cylinder = 0xFFu;
#ifndef OPENJ7_COLD_START
    g_phase_sync_injector_cut = 0u;
    phase_sync_by_misfire_enabled = 0u;
    phase_start_immediate_enabled = 0u;
    phase_idle_active = 0u;
    phase_interval_average = 0u;
    phase_interval_samples = 0u;
    phase_position_offset = 0u;
#endif
#if defined(ROTARY_ENGINE)
    Ignition_Rotary_Reset();
    Fuel_Rotary_Stop();
    rotary_tooth_period = 0u;
#endif
#ifndef OPENJ7_COLD_START
    dpkv_last_interval = 0u;
    dpkv_previous_capture = 0u;
    dpkv_previous_interval = 0u;
    dpkv_update_pending = 0u;
    dpkv_capture_initialized = 0u;
    dpkv_timeout = 0u;
#endif
#if defined(TRIGGER_60_2)
#ifndef OPENJ7_COLD_START
    crank_diag_capture = 0u;
    crank_diag_interval = 0u;
    crank_diag_phase = 0u;
    crank_diag_tooth = 0u;
    crank_diag_short = 0u;
    g_crank_interval_fault = 0u;
#endif
#endif
#ifndef OPENJ7_COLD_START
    dpkv_gap_seen = 0u;
    sensor_capture_gap = 0u;
    crank_tooth_in_revolution = 0u;
    crank_revolution_index = 0u;
    crank_fuel_event_pending = 0u;
    crank_fuel_event_slot = 0u;
#endif
    phase_current_tooth = SENSOR_PHASE_INITIAL_TOOTH;
    phase_current_sector = SENSOR_PHASE_INITIAL_SECTOR;
    phase_next_tooth = SENSOR_PHASE_INITIAL_TOOTH;
    phase_next_sector = SENSOR_PHASE_INITIAL_SECTOR;
#ifndef OPENJ7_COLD_START
    phase_skip_next_event = 0u;
    maf_window_armed = 0u;
#endif
#if defined(OPENJ7_SOFTWARE_BENCH)
#ifndef OPENJ7_COLD_START
    sensor_bench_override_active = 0u;
    sensor_bench_throttle = 0u;
    sensor_bench_coolant = 0u;
    g_sensor_rpm_bench_input = 0u;
#endif
#endif

    /* P1.3 остается входом для аппаратного захвата CC3. */
    /* CC3 аппаратно фиксирует положительный фронт. Синхронизацию задают
     * поиск пропуска и калибровка положения ВМТ, вход не инвертируется. */
    SENSOR_P1 |= 0x08u;
    SENSOR_T2CON = 0u;
    SENSOR_T2L = 0u;
    SENSOR_T2H = 0u;
    SENSOR_PRSC = SENSOR_TIMER2_PRESCALER;
    SENSOR_CTCON = SENSOR_CAPTURE_TIMER_CONTROL;
    SENSOR_T2CON = SENSOR_TIMER2_CONTROL;
    SENSOR_CCEN = SENSOR_CCEN_CRANK_SOURCE;
    SENSOR_IRCON0 &= (uint8_t)~SENSOR_IRCON0_IEX6;
#if !defined(OPENJ7_TEST_PHASE)
    SENSOR_IEN1 |= SENSOR_IEN1_EX6;
#endif
}

void Sensors_VSS_Timer1_ISR(uint8_t line_high)
{
    uint8_t index;

    if (line_high == 0u) {
        vss_edge_armed = 1u;
    } else if (vss_edge_armed != 0u) {
        vss_edge_armed = 0u;
        for (index = 0u; index < 3u; ++index) {
            if (vss_pulse_window[index] != 0xFFu) {
                ++vss_pulse_window[index];
            }
        }
    }
}

void Sensors_Update_VSS_20ms(void)
{
    uint8_t interval = Calibration_Scalar_J7_377_chislo_impulsov_u_dsa[0];
    uint8_t first_boundary;
    uint8_t second_boundary;
    uint8_t snapshot = vss_last_pulse_count;
    uint8_t rpm_index;
    uint16_t rpm;
    uint16_t ratio;
    uint8_t threshold;

    if (Sensors_CTP_Has_VSS_Sensor() == 0u || interval == 0u) {
        g_sensor_vehicle_moving = 0u;
        g_sensor_vss_speed_q4 = 0u;
        g_sensor_vss_rpm_index = 0u;
        g_sensor_vss_speed_raw = 0u;
        g_sensor_vss_valid = 0u;
        vss_window_tick = 0u;
        return;
    }
    g_sensor_vss_valid = 1u;

    first_boundary = (uint8_t)(interval / 3u);
    if (first_boundary == 0u) {
        first_boundary = 1u;
    }
    second_boundary = (uint8_t)(interval / 2u);
    if (second_boundary <= first_boundary) {
        second_boundary = (uint8_t)(first_boundary + 1u);
    }
    ++vss_window_tick;
    if (vss_window_tick == first_boundary) {
        snapshot = vss_pulse_window[0];
        vss_pulse_window[0] = 0u;
    } else if (vss_window_tick == second_boundary) {
        snapshot = vss_pulse_window[1];
        vss_pulse_window[1] = 0u;
    } else if (vss_window_tick >= interval) {
        snapshot = vss_pulse_window[2];
        vss_pulse_window[2] = 0u;
        vss_window_tick = 0u;
    }
    vss_last_pulse_count = snapshot;
    g_sensor_vss_speed_raw = snapshot;

    /* F948 = min(15, floor((F8AE + 2) / 4)); RAM_2D.5 uses calibrated hysteresis. */
    g_sensor_vss_speed_q4 = (uint8_t)((snapshot + 2u) >> 2);
    if (g_sensor_vss_speed_q4 > 15u) {
        g_sensor_vss_speed_q4 = 15u;
    }
    threshold = sensor_read_code_byte(g_sensor_vehicle_moving != 0u
        ? 0x60F0u : 0x60F1u);
    g_sensor_vehicle_moving = threshold < snapshot ? 1u : 0u;

    /* CALC_SPEED_RPM_INDEX: (F8AE * 256 / RPM) / 2, then CODE[0x9E3C]. */
    rpm = Sensor_Get_F94A_RPM();
    if (rpm == 0u) {
        g_sensor_vss_rpm_index = 0u;
        return;
    }
    ratio = (uint16_t)(((uint16_t)snapshot << 7) / rpm);
    if ((ratio >> 8) != 0u) {
        rpm_index = 0u;
    } else {
        rpm_index = (uint8_t)ratio;
        if (rpm_index >= Map_J7_199_indeks_po_skorosti_oborotam_COUNT) {
            rpm_index = Map_J7_199_indeks_po_skorosti_oborotam_COUNT - 1u;
        }
    }
    g_sensor_vss_rpm_index =
        Map_J7_199_indeks_po_skorosti_oborotam[rpm_index];
}

#if !defined(__SDCC) && !defined(__C51__)
uint8_t Sensors_Get_VSS_Speed_Index(void)
{
    return g_sensor_vss_rpm_index;
}
#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
uint8_t Sensors_Get_VSS_Speed_Raw(void)
{
    return g_sensor_vss_speed_raw;
}
#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
uint8_t Sensors_Get_Options_5F02(void)
{
    return sensor_read_code_byte(OPENJ7_CTP_FLAG_5F02_CODE_ADDRESS);
}
#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
uint8_t Sensors_Get_Options_5F01(void)
{
    return sensor_read_code_byte(OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS);
}

uint8_t Sensors_Get_Options_6052(void)
{
    return sensor_read_code_byte(OPENJ7_CTP_FLAG_6052_CODE_ADDRESS);
}
#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
uint8_t Sensors_Get_Hardware_6051(void)
{
    return sensor_read_code_byte(OPENJ7_CTP_FLAG_6051_CODE_ADDRESS);
}
#endif

/* Адреса CTP фиксированы в CODE; __bit сразу возвращает результат через carry. */
#if defined(__SDCC)
Sensors_CTP_Flag Sensors_CTP_Sync_Phase_By_Misfire_Enabled(void) __naked
{
    __asm
        mov     dptr,#0xFFCE
        clr     a
        movc    a,@a+dptr
        mov     c,acc.3
        ret
    __endasm;
}
#else
uint8_t Sensors_CTP_Has_Phase_Input(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_6051_CODE_ADDRESS) >> 5) & 1u);
}

uint8_t Sensors_CTP_Sync_Phase_By_Misfire_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F03_CODE_ADDRESS) >> 3) & 1u);
}
#endif

#if defined(__SDCC)
Sensors_CTP_Flag Sensors_CTP_Overrev_Cylinder_Cutoff_Enabled(void) __naked
{
    __asm
        mov     dptr,#0xFFCE
        clr     a
        movc    a,@a+dptr
        mov     c,acc.4
        ret
    __endasm;
}

Sensors_CTP_Flag Sensors_CTP_Launch_Cylinder_Cutoff_Enabled(void) __naked
{
    __asm
        mov     dptr,#0xFFCE
        clr     a
        movc    a,@a+dptr
        mov     c,acc.7
        ret
    __endasm;
}
#else
uint8_t Sensors_CTP_Overrev_Cylinder_Cutoff_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F03_CODE_ADDRESS) >> 4) & 1u);
}

uint8_t Sensors_CTP_Launch_Cylinder_Cutoff_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F03_CODE_ADDRESS) >> 7) & 1u);
}
#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
uint8_t Sensors_CTP_Has_VSS_Sensor(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_6052_CODE_ADDRESS) & 0x10u) != 0u);
}

uint8_t Sensors_CTP_Launch_Ignition_Retard_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS) & 0x04u) != 0u);
}

uint8_t Sensors_CTP_Idle_Adaptation_Disabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F01_CODE_ADDRESS) & 0x40u) != 0u);
}
#endif

#if defined(__SDCC)
Sensors_CTP_Flag Sensors_CTP_Phased_Start_Enabled(void) __naked
{
    __asm
        mov     dptr,#0xFFC9
        clr     a
        movc    a,@a+dptr
        rlc     a
        ret
    __endasm;
}

#if !defined(OPENJ7_FIXED_LAYOUT)
Sensors_CTP_Flag Sensors_CTP_Momentary_Idle_Enabled(void) __naked
{
    __asm
        mov     dptr,#0xFFCB
        clr     a
        movc    a,@a+dptr
        mov     c,acc.0
        ret
    __endasm;
}
#endif
#else
uint8_t Sensors_CTP_Phased_Start_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_6052_CODE_ADDRESS) >> 7) & 1u);
}

uint8_t Sensors_CTP_Momentary_Idle_Enabled(void)
{
    return (uint8_t)(sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) & 1u);
}
#endif

uint8_t Sensor_Read_AC_Request_Filter_Bit(void)
{
    uint8_t options_5f03 = sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F03_CODE_ADDRESS);
    uint8_t options_5f00 = sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS);

    /* code_5379: при штатном входе активное состояние ADC6 возвращает 0;
     * эта ветка возвращает 1, когда ASM принудительно задаёт входной бит. */
    if ((options_5f03 & 1u) == 0u && (options_5f00 & 0x08u) != 0u) {
        return 1u;
    }
    {
        uint8_t adc_code = HAL_ADC_Read_Byte(6u);

        if (g_hal_adc_foreground_byte_valid == 0u) {
            return 0u;
        }
        return ((adc_code & 0x80u) == 0u) ? 1u : 0u;
    }
}

#if !defined(__SDCC) && !defined(__C51__)
uint8_t Sensors_CTP_Coil_Paired_Mode_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) >> 1) & 1u);
}
#endif

#if !defined(__SDCC) && !defined(__C51__)
uint8_t Sensors_CTP_HIP9011_Enabled(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) >> 7) & 1u);
}
#endif

#if defined(__SDCC)
#if !defined(OPENJ7_FIXED_LAYOUT)
Sensors_CTP_Flag Sensors_CTP_Has_Oxygen_Sensor(void) __naked
{
    __asm
        mov     dptr,#0x6051
        clr     a
        movc    a,@a+dptr
        mov     c,acc.0
        ret
    __endasm;
}

Sensors_CTP_Flag Sensors_CTP_Wideband_Lambda_Enabled(void) __naked
{
    __asm
        mov     dptr,#0x5F00
        clr     a
        movc    a,@a+dptr
        mov     c,acc.3
        ret
    __endasm;
}

Sensors_CTP_Flag Sensors_CTP_Has_EGT_Sensor(void) __naked
{
    __asm
        mov     dptr,#0x5F00
        clr     a
        movc    a,@a+dptr
        mov     c,acc.5
        ret
    __endasm;
}
#endif
#else
uint8_t Sensors_CTP_Has_Oxygen_Sensor(void)
{
    return (uint8_t)(sensor_read_code_byte(
        OPENJ7_CTP_FLAG_6051_CODE_ADDRESS) & 1u);
}

uint8_t Sensors_CTP_Wideband_Lambda_Enabled(void)
{
    /* Options.3 в CODE[0x5F00] выбирает ШДК; иначе ASM читает канал ДК 2. */
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) >> 3) & 1u);
}

#if !defined(__SDCC) && !defined(__C51__)
uint8_t Sensors_CTP_Has_Air_Temp_Sensor(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_6051_CODE_ADDRESS) >> 4) & 1u);
}
#endif

uint8_t Sensors_CTP_Has_EGT_Sensor(void)
{
    return (uint8_t)((sensor_read_code_byte(
        OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) >> 5) & 1u);
}
#endif
static uint8_t phase_is_synchronized(void)
{
    return (g_phase_state == OPENJ7_PHASE_SYNCED_CAM
        || g_phase_state == OPENJ7_PHASE_SYNCED_MISFIRE) ? 1u : 0u;
}

static void sensor_clear_misfire_attempt(void)
{
    g_phase_sync_active = 0u;
    g_phase_sync_injector_cut = 0u;
    g_phase_sync_cylinder = 0xFFu;
    phase_interval_average = 0u;
    phase_interval_samples = 0u;
}

void Sensors_Reset_RPM_State(void)
{
    SENSOR_IEN1 &= (uint8_t)~SENSOR_IEN1_EX6;
#if defined(ROTARY_ENGINE)
    Ignition_Rotary_Reset();
    Fuel_Rotary_Stop();
    rotary_tooth_period = 0u;
#endif
#if defined(TRIGGER_60_2)
    crank_diag_phase = 0u;
    crank_diag_tooth = 0u;
    SENSOR_CCEN = (uint8_t)((SENSOR_CCEN & 0x3Fu) | 0x40u);
#endif
    SENSOR_IRCON0 &= (uint8_t)~SENSOR_IRCON0_IEX6;
    Sensors_Publish_RPM_Raw(0u);
    dpkv_last_interval = 0u;
    dpkv_previous_capture = 0u;
    dpkv_update_pending = 0u;
    dpkv_previous_interval = 0u;
    dpkv_capture_initialized = 0u;
    dpkv_timeout = 0u;
    dpkv_gap_seen = 0u;
    sensor_capture_gap = 0u;
    crank_tooth_in_revolution = 0u;
    crank_revolution_index = 0u;
    crank_fuel_event_pending = 0u;
    crank_fuel_event_slot = 0u;
    g_phase_index = 0u;
    g_teeth_counter = 0u;
    phase_current_tooth = SENSOR_PHASE_INITIAL_TOOTH;
    phase_current_sector = SENSOR_PHASE_INITIAL_SECTOR;
    phase_next_tooth = SENSOR_PHASE_INITIAL_TOOTH;
    phase_next_sector = SENSOR_PHASE_INITIAL_SECTOR;
    phase_skip_next_event = 0u;
    g_cam_sync_valid = 0u;
    g_sensor_cam_input_valid = 0u;
    sensor_cam_expected_level = 0u;
    sensor_clear_misfire_attempt();
    if (g_sensor_cam_input_configured != 0u) {
        g_phase_state = OPENJ7_PHASE_WAIT_CAM;
    } else if (phase_sync_by_misfire_enabled != 0u) {
        g_phase_state = OPENJ7_PHASE_UNKNOWN;
    } else {
        g_phase_state = OPENJ7_PHASE_CRANK_ONLY;
    }
}

static void sensor_sync_from_cam(void)
{
    uint8_t marker_tooth = Sync_Cam_Marker_Tooth[0];

    if (marker_tooth == 0u
            || marker_tooth > TRIGGER_POSITIONS_PER_720) {
        g_phase_state = OPENJ7_PHASE_WAIT_CAM;
        g_cam_sync_valid = 0u;
        return;
    }
    sensor_align_phase_to_current_tooth(marker_tooth);
    g_phase_index = 0u;
    g_phase_state = OPENJ7_PHASE_SYNCED_CAM;
    g_cam_sync_valid = 1u;
    sensor_clear_misfire_attempt();
}

static void sensor_arm_misfire_sync(void)
{
    if (g_phase_sync_active != 0u) {
        return;
    }
    g_phase_sync_active = 1u;
    g_phase_sync_injector_cut = 1u;
    g_phase_sync_cylinder = Sensors_Get_Firing_Order_Cylinder(0u);
    phase_interval_average = 0u;
    phase_interval_samples = 0u;
}

void Phase_Sync_Init(uint8_t has_cam_sensor, uint8_t sync_by_misfire,
    uint8_t phased_start_enabled)
{
    g_sensor_cam_input_configured = has_cam_sensor != 0u ? 1u : 0u;
    g_sensor_cam_input_valid = 0u;
    sensor_cam_expected_level = 0u;
    sensor_cam_reference_state = 0u;
    if (has_cam_sensor != 0u) {
        SENSOR_P1 |= 0x04u;
    }
    g_cam_sync_valid = 0u;
    sensor_clear_misfire_attempt();
    phase_interval_average = 0u;
    phase_interval_samples = 0u;
    phase_position_offset = 0u;
    phase_idle_active = 0u;
    phase_sync_by_misfire_enabled = sync_by_misfire != 0u ? 1u : 0u;
    phase_start_immediate_enabled = phased_start_enabled != 0u ? 1u : 0u;

    if (has_cam_sensor != 0u) {
        g_phase_state = OPENJ7_PHASE_WAIT_CAM;
    } else if (phase_sync_by_misfire_enabled != 0u) {
        /* Принудительный пропуск разрешается только после producer ХХ. */
        g_phase_state = OPENJ7_PHASE_UNKNOWN;
    } else {
        /* Сохраняет прежний crank-only режим без принудительного пропуска. */
        g_phase_state = OPENJ7_PHASE_CRANK_ONLY;
    }
}

void Sensors_Set_Idle_Active(uint8_t idle_active,
    uint8_t cam_dtc_active)
{
    if (phase_idle_active != 0u && idle_active == 0u) {
        /* code_4CD7 копирует RAM_22.4 в FF53.0 при переходе с ХХ. */
        g_sensor_drt_phase_reference = sensor_cam_reference_state != 0u;
    }
    phase_idle_active = idle_active != 0u ? 1u : 0u;

    /* Полученная однажды фаза защёлкнута до следующего запуска двигателя.
     * Отказ ДФ после синхронизации не переводит мотор обратно в pair mode.
     */
    if (phase_is_synchronized() != 0u) {
        return;
    }

    if (g_sensor_cam_input_configured != 0u) {
        if (g_sensor_cam_input_valid != 0u
                && (phase_start_immediate_enabled != 0u
                    || phase_idle_active != 0u)) {
            sensor_sync_from_cam();
            return;
        }

        if (phase_idle_active != 0u
                && phase_sync_by_misfire_enabled != 0u
                && cam_dtc_active != 0u
                && g_sensor_cam_input_valid == 0u) {
            g_phase_state = OPENJ7_PHASE_WAIT_CAM;
            sensor_arm_misfire_sync();
            return;
        }

        sensor_clear_misfire_attempt();
        g_phase_state = OPENJ7_PHASE_WAIT_CAM;
        return;
    }

    if (phase_sync_by_misfire_enabled == 0u) {
        sensor_clear_misfire_attempt();
        g_phase_state = OPENJ7_PHASE_CRANK_ONLY;
        return;
    }

    if (phase_idle_active != 0u) {
        g_phase_state = OPENJ7_PHASE_UNKNOWN;
        sensor_arm_misfire_sync();
    } else {
        sensor_clear_misfire_attempt();
        g_phase_state = OPENJ7_PHASE_UNKNOWN;
    }
}

static uint8_t average_32(OPENJ7_XDATA Sensor_Average_State *state)
{
    uint8_t sample = state->pending_sample;
    uint8_t count = state->count;
    uint8_t position = state->position;
    uint16_t sum = state->sum;

    if (count < SENSOR_AVERAGE_WINDOW) {
        ++count;
    } else {
        sum = (uint16_t)(sum - state->samples[position]);
    }
    /* Локальная сумма исключает повторное вычисление адресов полей в XDATA. */
    sum = (uint16_t)(sum + sample);
    state->samples[position] = sample;
    state->sum = sum;
    state->count = count;
    state->position = (uint8_t)((position + 1u) & 0x1Fu);
    return (uint8_t)((sum + (uint16_t)(count / 2u)) / count);
}

uint16_t Sensors_Get_DPKV_Interval(void)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    return smoke_crank_interval;
#else
    uint8_t interrupts_were_enabled =
        (SENSOR_IEN0 & SENSOR_IEN0_EA) != 0u ? 1u : 0u;
    uint16_t interval;

    SENSOR_IEN0 &= (uint8_t)~SENSOR_IEN0_EA;
    interval = dpkv_last_interval;
    if (interrupts_were_enabled != 0u) {
        SENSOR_IEN0 |= SENSOR_IEN0_EA;
    }
    return interval;
#endif
}

uint8_t Sensors_DPKV_Signal_Present(void)
{
    uint8_t capture_was_enabled;
    uint8_t initialized;
    uint16_t last_capture;
    uint16_t interval;
    uint16_t now;
    uint16_t elapsed;
    uint16_t timeout;

    /* Снимок коротко защищён только от нового захвата ДПКВ. */
    capture_was_enabled = SENSOR_EX6 != 0u ? 1u : 0u;
    SENSOR_EX6 = 0u;
    initialized = dpkv_capture_initialized;
    last_capture = dpkv_previous_capture;
    interval = dpkv_last_interval;
    if (capture_was_enabled != 0u) {
        SENSOR_EX6 = 1u;
    }
    /* Время читается после захвата, чтобы не вычитать будущее из прошлого. */
    now = HAL_Timer2_Get();

    if (initialized == 0u || interval == 0u) {
        return 0u;
    }

    elapsed = (uint16_t)(now - last_capture);
    timeout = interval > 32767u ? 0xFFFFu : (uint16_t)(interval << 1);
    return elapsed <= timeout ? 1u : 0u;
}

uint8_t Sensors_Take_DPKV_Update(void)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
    if (dpkv_update_pending == 0u) {
        return 0u;
    }
    --dpkv_update_pending;
    return 1u;
#else
    uint8_t interrupts_were_enabled =
        (SENSOR_IEN0 & SENSOR_IEN0_EA) != 0u ? 1u : 0u;
    uint8_t pending;

    SENSOR_IEN0 &= (uint8_t)~SENSOR_IEN0_EA;
    pending = dpkv_update_pending;
    if (pending != 0u) {
        --dpkv_update_pending;
    }
    if (interrupts_were_enabled != 0u) {
        SENSOR_IEN0 |= SENSOR_IEN0_EA;
    }
    return pending;
#endif
}

uint8_t Sensors_Take_Crank_Fuel_Event(void)
{
    uint8_t slot = 0xFFu;
    uint8_t interrupts_were_enabled =
        (SENSOR_IEN0 & SENSOR_IEN0_EA) != 0u ? 1u : 0u;

    SENSOR_IEN0 &= (uint8_t)~SENSOR_IEN0_EA;
    if (crank_fuel_event_pending != 0u) {
        slot = crank_fuel_event_slot;
        crank_fuel_event_pending = 0u;
    }
    if (interrupts_were_enabled != 0u) {
        SENSOR_IEN0 |= SENSOR_IEN0_EA;
    }
    return slot;
}

void Sensors_Update_Phase_Scheduler(uint8_t phase_target)
{
    uint8_t current;
    uint8_t next;
    uint8_t distance;
    uint8_t sector;
    uint8_t interrupts_were_enabled;

    if (phase_current_tooth != phase_next_tooth
            || phase_target >= 120u
            || phase_current_sector >= 4u) {
        return;
    }
    current = (uint8_t)(((phase_current_sector ^ 0x02u)
        * SENSOR_PHASE_SECTOR_POSITIONS) + phase_current_tooth);
    if (current == phase_target) {
        return;
    }
    if (current > phase_target) {
        distance = (uint8_t)(current - phase_target);
        if (distance < 60u) {
            next = (uint8_t)(current - 1u);
        } else {
            next = current == 119u ? 0u : (uint8_t)(current + 1u);
        }
    } else {
        distance = (uint8_t)(phase_target - current);
        if (distance < 60u) {
            next = current == 119u ? 0u : (uint8_t)(current + 1u);
        } else {
            next = current == 0u ? 119u : (uint8_t)(current - 1u);
        }
    }
    if (next >= 90u) {
        sector = 3u;
        next = (uint8_t)(next - 90u);
    } else if (next >= 60u) {
        sector = 2u;
        next = (uint8_t)(next - 60u);
    } else if (next >= 30u) {
        sector = 1u;
        next = (uint8_t)(next - 30u);
    } else {
        sector = 0u;
    }
    interrupts_were_enabled =
        (SENSOR_IEN0 & SENSOR_IEN0_EA) != 0u ? 1u : 0u;
    SENSOR_IEN0 &= (uint8_t)~SENSOR_IEN0_EA;
    phase_next_tooth = next;
    phase_next_sector = (uint8_t)(sector ^ 0x02u);
    if (interrupts_were_enabled != 0u) {
        SENSOR_IEN0 |= SENSOR_IEN0_EA;
    }
}

uint8_t Sensor_Read_Throttle(void)
{
#if defined(OPENJ7_SOFTWARE_BENCH)
    if (sensor_bench_override_active != 0u) {
        g_sensor_throttle_adc_average = sensor_bench_throttle;
        g_sensor_throttle_valid = 1u;
        return sensor_bench_throttle;
    }
#endif
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    g_sensor_throttle_adc_average = smoke_throttle;
    g_sensor_throttle_valid = 1u;
    return smoke_throttle;
#else
    uint8_t adc_code = HAL_ADC_Read_Byte(OPENJ7_ADC_SELECTOR_THROTTLE);
    uint8_t sample;
    uint8_t position;
    uint8_t difference;
    uint16_t scaled;

    if (g_hal_adc_foreground_byte_valid == 0u) {
        g_sensor_throttle_valid = 0u;
        return g_sensor_throttle_raw;
    }
    sample = adc_code;

    /* 32-выборочное среднее по SPEC-sensors; cadence задаёт вызывающий цикл.
     * TODO: Stage 4 — проверить baseline и перевод raw ADC в проценты ДПДЗ. */
    if (throttle_average_state.position == 0u) {
        throttle_adaptation_min = sample;
        throttle_adaptation_max = sample;
    } else {
        if (sample < throttle_adaptation_min) {
            throttle_adaptation_min = sample;
        } else if (sample > throttle_adaptation_max) {
            throttle_adaptation_max = sample;
        }
    }
    throttle_average_state.pending_sample = sample;
    sample = average_32(&throttle_average_state);
    g_sensor_throttle_adc_average = sample;
    if (throttle_average_state.position == 0u) {
        if ((uint8_t)(throttle_adaptation_max - throttle_adaptation_min)
                <= Calibration_Scalar_J7_337_shirina_polosy_adaptatsii_dpdz[0]
                && sample > throttle_adaptation_reference) {
            throttle_adaptation_reference = (uint8_t)(sample + 1u);
            throttle_adaptation_offset = throttle_adaptation_reference;
        }
    }
    sample = sample > throttle_adaptation_offset
        ? (uint8_t)(sample - throttle_adaptation_offset)
        : 0u;
    scaled = (uint16_t)sample
        * Calibration_Scalar_J7_338_koeffitsient_tarirovki_dpdz[0];
    position = (uint8_t)(scaled >> 8);
    if (position > Calibration_Scalar_J7_340_maksimalnoe_polozhenie_drosselya[0]) {
        position = Calibration_Scalar_J7_340_maksimalnoe_polozhenie_drosselya[0];
    }
    if (throttle_position_initialized == 0u) {
        throttle_position_initialized = 1u;
        throttle_published_position = position;
    } else {
        difference = (uint8_t)(position - throttle_previous_position);
        if ((int8_t)difference < 0) {
            difference = (uint8_t)(0u - difference);
        }
        if (difference < Calibration_Scalar_J7_341_skorost_izmeneniya_polozheniya_drosselya[0]) {
            throttle_published_position = position;
        }
    }
    throttle_previous_position = position;
    g_sensor_throttle_valid = 1u;
    return throttle_published_position;
#endif
}

uint8_t Sensor_Read_MAP(void)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    g_sensor_map_valid = 1u;
    return smoke_map;
#else
    uint8_t map_selector =
        (sensor_read_code_byte(OPENJ7_CTP_FLAG_5F00_CODE_ADDRESS) & 0x10u)
            != 0u
        ? OPENJ7_ADC_SELECTOR_MAP_ALT : OPENJ7_ADC_SELECTOR_MAP;
    int16_t adc_result;
    uint8_t sample;
    uint8_t minimum_code =
        Calibration_Scalar_J7_351_min_napryazhenie_atsp_dad_dlya_diagnostiki[0];
    uint8_t maximum_code =
        Calibration_Scalar_J7_352_maks_napryazhenie_atsp_dad_dlya_diagnostiki[0];
    uint16_t sample_q6;

    /* READ_ADC в J7ESA пишет selector 3/5 прямо в ADCON1 и возвращает ADDATH. */
    adc_result = HAL_ADC_Read_Request((uint8_t)(0x80u | map_selector));
    if (adc_result < 0) {
        g_hal_adc_foreground_byte_valid = 0u;
        g_sensor_map_valid = 0u;
        g_sensor_map_raw = 0u;
        map_pressure_filter_q6 = 0u;
        map_pressure_filter_initialized = 0u;
        return 0u;
    }
    g_hal_adc_foreground_byte_valid = 1u;
    sample = (uint8_t)adc_result;
    if (minimum_code >= maximum_code || sample <= minimum_code
            || sample > maximum_code) {
        g_sensor_map_valid = 0u;
        map_pressure_filter_q6 = 0u;
        map_pressure_filter_initialized = 0u;
        return sample;
    }
    sample_q6 = (uint16_t)sample << 6;

    if (map_pressure_filter_initialized == 0u) {
        map_pressure_filter_q6 = sample_q6;
        map_pressure_filter_initialized = 1u;
    } else if (sample_q6 >= map_pressure_filter_q6) {
        uint16_t difference = (uint16_t)(sample_q6
            - map_pressure_filter_q6);
        map_pressure_filter_q6 = (uint16_t)(map_pressure_filter_q6
            + map_pressure_filter_step(difference,
                Calibration_Scalar_J7_206_koeffitsient_filtra_davleniya[0]));
    } else {
        uint16_t difference = (uint16_t)(map_pressure_filter_q6
            - sample_q6);
        map_pressure_filter_q6 = (uint16_t)(map_pressure_filter_q6
            - map_pressure_filter_step(difference,
                Calibration_Scalar_J7_206_koeffitsient_filtra_davleniya[0]));
    }
    g_sensor_map_valid = 1u;
    return (uint8_t)(map_pressure_filter_q6 >> 6);
#endif
}

#if defined(__SDCC)
uint16_t Sensor_Read_MAP_Pressure(void) __naked
{
    __asm
        mov     dptr,#_g_sensor_map_raw
        movx    a,@dptr
        mov     r7,a
        mov     r6,#0x00

        mov     dptr,#_Calibration_Scalar_J7_346_smeschenie_kharakteristiki_dad
        clr     a
        movc    a,@a+dptr
        add     a,r7
        mov     r7,a
        inc     dptr
        clr     a
        movc    a,@a+dptr
        addc    a,r6
        mov     r6,a

        mov     dptr,#_Calibration_Scalar_J7_345_haklon_kharakteristiki_dad
        clr     a
        movc    a,@a+dptr
        mov     r4,a
        inc     dptr
        clr     a
        movc    a,@a+dptr
        mov     r5,a
        mov     _SENSOR_MD0,r7
        mov     _SENSOR_MD1,r6
        mov     _SENSOR_MD4,r4
        mov     _SENSOR_MD5,r5
        nop
        nop
        nop
        nop

        mov     a,_SENSOR_MD3
        jnz     sensor_map_pressure_saturated
        mov     _SENSOR_MD0,_SENSOR_MD1
        mov     _SENSOR_MD1,_SENSOR_MD2
        sjmp    sensor_map_pressure_scaled
sensor_map_pressure_saturated:
        mov     _SENSOR_MD0,#0xFF
        mov     _SENSOR_MD1,#0xFF
sensor_map_pressure_scaled:
        mov     dptr,#_Calibration_Scalar_J7_349_tsilindrovyy_obem_dvigatelya
        clr     a
        movc    a,@a+dptr
        mov     _SENSOR_MD4,a
        inc     dptr
        clr     a
        movc    a,@a+dptr
        mov     _SENSOR_MD5,a
        nop
        nop
        nop
        nop
        mov     dpl,_SENSOR_MD2
        mov     dph,_SENSOR_MD3
        ret
    __endasm;
}
#else
uint16_t Sensor_Read_MAP_Pressure(void)
{
    uint16_t input = (uint16_t)g_sensor_map_raw
        + (uint16_t)Calibration_Scalar_J7_346_smeschenie_kharakteristiki_dad[0];
    uint16_t slope =
        Calibration_Scalar_J7_345_haklon_kharakteristiki_dad[0];
    uint16_t displacement =
        Calibration_Scalar_J7_349_tsilindrovyy_obem_dvigatelya[0];

    SENSOR_MD0 = (uint8_t)input;
    SENSOR_MD1 = (uint8_t)(input >> 8);
    SENSOR_MD4 = (uint8_t)slope;
    SENSOR_MD5 = (uint8_t)(slope >> 8);
    if (SENSOR_MD3 != 0u) {
        SENSOR_MD0 = 0xFFu;
        SENSOR_MD1 = 0xFFu;
    } else {
        SENSOR_MD0 = SENSOR_MD1;
        SENSOR_MD1 = SENSOR_MD2;
    }
    SENSOR_MD4 = (uint8_t)displacement;
    SENSOR_MD5 = (uint8_t)(displacement >> 8);
    return (uint16_t)((uint16_t)SENSOR_MD3 << 8) | SENSOR_MD2;
}
#endif

void Sensors_Timer1_ISR(void)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
    g_sensor_maf_airflow_valid = 0u;
#else
    uint16_t airflow;
    uint16_t sum;
    uint8_t adc_index;
    int16_t adc_result;
#if defined(__SDCC)
    __critical {
#else
    uint8_t previous_ea = HAL_Interrupts_Save();
#endif
    if (dpkv_timeout > 1u) {
        --dpkv_timeout;
    }
#if defined(__SDCC)
    }
#else
    HAL_Interrupts_Restore(previous_ea);
#endif

    /* TF1_0: MAF samples use ADCON1=3 once per Timer-1 interrupt. */
    if ((Sensors_Get_Options_5F02() & 0x01u) != 0u) {
        g_sensor_maf_airflow_valid = 0u;
        g_sensor_maf_adc_code = 0u;
        maf_sample_sum = 0u;
        maf_sample_count = 0u;
        maf_snapshot_ready = 0u;
        return;
    }
    if (maf_sample_count == 0xFFu) {
        return;
    }

    if (g_hal_adc_busy != 0u) {
        g_sensor_maf_airflow_valid = 0u;
        return;
    }
    /* Старший байт прямого запроса 0x03 уже равен ADC >> 2. */
    adc_result = HAL_ADC_Read_Request(0xC3u);
    if (adc_result < 0) {
        g_sensor_maf_airflow_valid = 0u;
        g_sensor_maf_adc_code = 0u;
        return;
    }
    adc_index = (uint8_t)adc_result;
    g_sensor_maf_adc_code = adc_index;
    airflow = Calibration_MAF_Read(adc_index);
    g_sensor_maf_airflow = airflow;
    g_sensor_maf_airflow_valid = 1u;

    /* code_8A2 сохраняет сумму и счётчик только без переноса из RAM_31. */
    sum = (uint16_t)(maf_sample_sum + airflow);
    if (sum < maf_sample_sum) {
        return;
    }
    maf_sample_sum = sum;
    ++maf_sample_count;
#endif
}

void Sensors_Update_MAF_Shutdown_Delay(uint8_t voltage_code)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
    (void)voltage_code;
#else
    uint8_t threshold =
        Calibration_Scalar_J7_426_napryazhenie_otklyucheniya_pitaniya[0];

    /* ASM code_3761 начинает задержку при raw F80D <= CODE[60CA]. */
    if (voltage_code <= threshold) {
        if (g_sensor_poweroff_pending == 0u) {
            if (maf_shutdown_delay_count != 0xFFu) {
                ++maf_shutdown_delay_count;
            }
            if (maf_shutdown_delay_count >=
                    Calibration_Scalar_J7_429_zaderzhka_otklyucheniya_pitaniya[0]) {
                g_sensor_poweroff_pending = 1u;
            }
        }
    } else {
        maf_shutdown_delay_count = 0u;
        g_sensor_poweroff_pending = 0u;
    }
#endif
}

uint16_t Sensors_Get_MAF_Airflow_Or(uint16_t fallback)
{
    uint16_t airflow;
    uint8_t valid;
#if defined(__SDCC)
    __critical {
        airflow = g_sensor_maf_airflow;
        valid = g_sensor_maf_airflow_valid;
    }
#else
    uint8_t previous_ea = HAL_Interrupts_Save();

    airflow = g_sensor_maf_airflow;
    valid = g_sensor_maf_airflow_valid;
    HAL_Interrupts_Restore(previous_ea);
#endif
    return valid != 0u ? airflow : fallback;
}

void Sensors_Update_MAF_Fuel_Load(void)
{
    uint8_t capture_was_enabled;
    uint8_t use_map_load;
    uint8_t sample_count;
    uint16_t rounded_sum;
    uint16_t mean;

    use_map_load = (uint8_t)(Sensors_Get_Options_5F02() & 0x01u);
    if (use_map_load != 0u) {
        g_sensor_maf_fuel_load = 0u;
        g_sensor_maf_fuel_load_valid = 0u;
        return;
    }
    if (maf_snapshot_ready == 0u) {
        return;
    }

    /* Снимок публикует INT6; не блокируем Timer1 и Compare глобально. */
    capture_was_enabled = SENSOR_EX6 != 0u ? 1u : 0u;
    SENSOR_IEN1 &= (uint8_t)~SENSOR_IEN1_EX6;
    rounded_sum = maf_snapshot_sum;
    sample_count = maf_snapshot_count;
    maf_snapshot_ready = 0u;
    if (capture_was_enabled != 0u) {
        SENSOR_IEN1 |= SENSOR_IEN1_EX6;
    }
    if (sample_count == 0u) {
        maf_sample_sum = 0u;
        maf_sample_count = 0u;
        g_sensor_maf_fuel_load = 0u;
        g_sensor_maf_fuel_load_valid = 0u;
        return;
    }

    if (rounded_sum <= (uint16_t)(0xFFFFu - (sample_count >> 1))) {
        rounded_sum = (uint16_t)(rounded_sum + (sample_count >> 1));
    } else {
        rounded_sum = 0xFFFFu;
    }
    mean = (uint16_t)(rounded_sum / sample_count);
    /* Producer code_177E публикует округлённое среднее минус 1000 в F808:F809. */
    g_sensor_maf_fuel_load = g_sensor_poweroff_pending != 0u
        ? 0u : (mean > 1000u ? (uint16_t)(mean - 1000u) : 0u);
    g_sensor_maf_fuel_load_valid = 1u;
}

uint8_t Sensor_Read_Coolant(void)
{
#if defined(OPENJ7_SOFTWARE_BENCH)
    if (sensor_bench_override_active != 0u) {
        g_sensor_coolant_valid = 1u;
        return sensor_bench_coolant;
    }
#endif
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    g_sensor_coolant_valid = 1u;
    return smoke_coolant;
#else
    /* Возвращает усреднённый ADC8; температурная кривая применяется отдельно. */
    uint8_t adc_code = HAL_ADC_Read_Byte(OPENJ7_ADC_SELECTOR_COOLANT);
    uint8_t sample;

    if (g_hal_adc_foreground_byte_valid == 0u) {
        g_sensor_coolant_valid = 0u;
        return g_sensor_coolant_raw;
    }
    sample = adc_code;
    if (sample < 2u || sample > 253u) {
        g_sensor_coolant_valid = 0u;
        return sample;
    }

    g_sensor_coolant_valid = 1u;
    /* Sensor_Get_Coolant_Temperature_Code применяет калибровочную кривую. */
    coolant_average_state.pending_sample = sample;
    return average_32(&coolant_average_state);
#endif
}

uint8_t Sensor_Read_Air_Temp(void)
{
#if defined(OPENJ7_ADC_SELECTOR_AIR_TEMP)
    g_sensor_air_temp_selector_configured = 1u;
    if (Sensors_CTP_Has_Air_Temp_Sensor() == 0u) {
        g_sensor_air_temp_valid = 0u;
        return g_sensor_air_temp_raw;
    }
    {
        uint8_t adc_code = HAL_ADC_Read_Byte(OPENJ7_ADC_SELECTOR_AIR_TEMP);

        if (g_hal_adc_foreground_byte_valid == 0u) {
            g_sensor_air_temp_raw = 0u;
            g_sensor_air_temp_valid = 0u;
            return g_sensor_air_temp_raw;
        }
        g_sensor_air_temp_raw = adc_code;
        g_sensor_air_temp_valid = 1u;
    }
#else
    /* Без селектора выборку нельзя считать валидным измерением. */
    g_sensor_air_temp_selector_configured = 0u;
    g_sensor_air_temp_valid = 0u;
#endif
    return g_sensor_air_temp_raw;
}

uint8_t Sensor_Get_Air_Temperature_Code(void)
{
    uint8_t index;
    uint8_t fraction;
    uint8_t calibrated;
    uint8_t base;
    uint16_t product;

    if (g_sensor_air_temp_valid == 0u) {
        /* ASM code_3A40 подставляет CODE[0x60B9] при отказе датчика. */
        g_sensor_air_temp_code =
            Calibration_Scalar_J7_500_raschetnaya_temperatura_pri_avarii_dtv[0];
        return g_sensor_air_temp_code;
    }

    index = (uint8_t)(g_sensor_air_temp_raw >> 4);
    fraction = (uint8_t)(g_sensor_air_temp_raw & 0x0Fu);
    base = Map_J7_332_tarirovka_dtv[index];
    calibrated = base;
    if (fraction != 0u) {
        /* Тарировка строго убывает; формула точно сохраняет округление Q8. */
        product = (uint16_t)((uint16_t)(base
            - Map_J7_332_tarirovka_dtv[index + 1u]) * fraction);
        calibrated = (uint8_t)(base - (product >> 4));
    }
    /* CODE[0x6126] идёт на убывание; исходный reader вычитает 20 и
     * насыщает результат снизу нулём после линейной интерполяции. */
    g_sensor_air_temp_code = calibrated > 0x14u
        ? (uint8_t)(calibrated - 0x14u) : 0u;
    return g_sensor_air_temp_code;
}

uint8_t Sensor_Read_Exhaust_Temp(void)
{
    int16_t adc_code;

    g_sensor_egt_valid = 0u;
    if (Sensors_CTP_Has_EGT_Sensor() && (adc_code = HAL_ADC_Read_Request(0xD9u)) >= 0) {
        g_sensor_egt_code = Map_J7_444_tarirovka_dtog[(uint8_t)adc_code];
        g_sensor_egt_valid = 1u;
    }
    return g_sensor_egt_code;
}

void Sensor_Update_Expected_Exhaust_Temp(uint16_t airflow_value,
    uint8_t fuel_cut_active)
{
    uint16_t scaled_flow;
    uint8_t target;
    uint8_t flow_coefficient;
    uint8_t time_constant;
    uint16_t target_q8;
    uint16_t magnitude;
    uint16_t low_product;
    uint16_t high_product;
    uint16_t step;
    uint8_t negative;

    /* ASM code_3E22 runs code_B6C7 once per 0x32 scheduler passes. */
    ++egt_update_divider;
    if (egt_update_divider < 0x32u) {
        return;
    }
    egt_update_divider = 0u;
    if (g_sensor_lambda_standard_thresholds == 0u) {
        return;
    }

    flow_coefficient =
        Calibration_Scalar_J7_455_koeffitsient_kvantovaniya_mrv_na_32[0];
    scaled_flow = Calibration_Multiply_U16_Q8(
        airflow_value, flow_coefficient);
    if (scaled_flow > 0xF0u) {
        scaled_flow = 0xF0u;
    }

    g_sensor_egt_airflow_index = (uint8_t)((scaled_flow + 4u) >> 3);
    /* scaled_flow is capped at 240, so this index is at most 30 (table: 39). */

    if (fuel_cut_active != 0u) {
        target = Calibration_Scalar_J7_433_ozhidaemaya_temperatura_og_v_rezhime_otsechki_topliva[0];
    } else {
        target = Map_J7_435_ozhidaemaya_temperatura_og_v_rabochikh_rezhimakh[
            g_sensor_egt_airflow_index];
    }
    time_constant = Calibration_Read_Curve(
        Map_J7_436_postoyannaya_vremeni_vypusknoy_truby,
        g_sensor_egt_airflow_index);

    /* ASM stores the exhaust-pipe filter state as little-endian Q8 in F894/895. */
    target_q8 = (uint16_t)target << 8;
    negative = target_q8 < g_sensor_egt_expected_q8;
    magnitude = negative != 0u
        ? (uint16_t)(g_sensor_egt_expected_q8 - target_q8)
        : (uint16_t)(target_q8 - g_sensor_egt_expected_q8);
    low_product = (uint16_t)(uint8_t)magnitude * time_constant;
    high_product = (uint16_t)(magnitude >> 8) * time_constant;
    step = (uint16_t)(high_product
        + (negative != 0u
            ? (uint16_t)((low_product + 0xFFu) >> 8)
            : (uint16_t)(low_product >> 8)));
    if (negative != 0u) {
        g_sensor_egt_expected_q8 = (uint16_t)(
            g_sensor_egt_expected_q8 - step);
    } else {
        g_sensor_egt_expected_q8 = (uint16_t)(
            g_sensor_egt_expected_q8 + step);
    }
}

static void sensor_lambda_invalidate_sample(void)
{
    g_sensor_afr = 0xFFu;
    g_sensor_afr_valid = 0u;
    g_sensor_narrowband_lean = 0u;
    sensor_lambda_filter_initialized = 0u;
    sensor_lambda_ready_window = 0u;
    sensor_lambda_ready_delay = 0u;
    sensor_lambda_ready = 0u;
    Lambda_Reset_Correction();
}

uint8_t Sensor_Read_AFR(uint8_t coolant_code)
{
    int16_t adc_code;
    uint8_t voltage_q2;
    uint8_t lean_rich_threshold;
    uint8_t rich_lean_threshold;

    sensor_lambda_update_threshold_mode(coolant_code);

    if (Sensors_CTP_Has_Oxygen_Sensor() == 0u) {
        g_sensor_lambda_narrowband_mode = 0u;
        sensor_lambda_invalidate_sample();
        return g_sensor_afr;
    }

#if defined(OPENJ7_WIDEBAND_ADC_REQUEST)
    if (Sensors_CTP_Wideband_Lambda_Enabled() != 0u) {
        g_sensor_lambda_narrowband_mode = 0u;
        int16_t adc_result = HAL_ADC_Read_Request(
            (uint8_t)OPENJ7_WIDEBAND_ADC_REQUEST);
        uint16_t adc_sample;
        uint8_t adc_index;

        if (adc_result < 0) {
            sensor_lambda_invalidate_sample();
            return g_sensor_afr;
        }
        adc_sample = (uint16_t)adc_result;
        if (adc_sample <= 4u || adc_sample >= 1019u) {
            sensor_lambda_invalidate_sample();
            return g_sensor_afr;
        }
        adc_index = (uint8_t)(adc_sample >> 2);

        /* Старший байт полного кода АЦП индексирует CODE[0x62AC..0x63AB]. */
        g_sensor_afr = Map_J7_395_tarirovka_shdk[adc_index];
        g_sensor_afr_valid = 1u;
        return g_sensor_afr;
    }
#endif

    g_sensor_lambda_narrowband_mode = 1u;
    /* code_E7C6 возвращает ADDATH — старшие 8 бит 10-битного ADC. */
    adc_code = HAL_ADC_Read_Request(0x02u);
    if (adc_code < 0
            || (uint16_t)((uint16_t)adc_code - 0x028u)
                > (0x3BFu - 0x028u)) {
        sensor_lambda_invalidate_sample();
        return g_sensor_afr;
    }
    voltage_q2 = (uint8_t)(adc_code >> 2);
    if (sensor_lambda_filter_initialized == 0u) {
        sensor_lambda_filtered = voltage_q2;
        sensor_lambda_filter_initialized = 1u;
    } else {
        uint8_t previous = sensor_lambda_filtered;
        uint8_t difference = (uint8_t)(previous ^ voltage_q2);
        uint8_t average = (uint8_t)((previous & voltage_q2)
            + (difference >> 1));

        /* Округление направлено к новой выборке, как в signed filter ASM. */
        if (voltage_q2 > previous && (difference & 1u) != 0u) {
            ++average;
        }
        sensor_lambda_filtered = average;
    }

    /* F964 — F811*4 с естественным переполнением байта, как в code_3BCF. */
    voltage_q2 = (uint8_t)(sensor_lambda_filtered << 2);
    if (g_sensor_lambda_standard_thresholds != 0u) {
        lean_rich_threshold =
            Calibration_Scalar_J7_390_napryazhenie_pereklyucheniya_lean_rich[0];
        rich_lean_threshold =
            Calibration_Scalar_J7_391_napryazhenie_pereklyucheniya_rich_lean[0];
    } else {
        lean_rich_threshold =
            Calibration_Scalar_J7_392_napryazhenie_pereklyucheniya_lean_rich_2[0];
        rich_lean_threshold =
            Calibration_Scalar_J7_393_napryazhenie_pereklyucheniya_rich_lean_2[0];
    }
    if (g_sensor_narrowband_lean != 0u) {
        if (voltage_q2 >= lean_rich_threshold) {
            g_sensor_narrowband_lean = 0u;
        }
    } else if (voltage_q2 < rich_lean_threshold) {
        g_sensor_narrowband_lean = 1u;
    }
    sensor_lambda_ready_window = (uint8_t)(
        voltage_q2 > Calibration_Scalar_J7_386_minimalnoe_napryazhenie_gotovnosti[0]
        && voltage_q2 <= Calibration_Scalar_J7_387_maksimalnoe_napryazhenie_gotovnosti[0]);
    g_sensor_afr = sensor_lambda_filtered;
    g_sensor_afr_valid = sensor_lambda_ready;
    return sensor_lambda_filtered;
}

void Sensors_Lambda_Notify_Second_Tick(uint8_t heater_active)
{
    if (g_sensor_lambda_narrowband_mode == 0u) {
        return;
    }

    if (heater_active == 0u) {
        sensor_lambda_heater_seconds = 0u;
        sensor_lambda_ready_delay = 0u;
        sensor_lambda_ready = 0u;
        return;
    }
    if (sensor_lambda_ready == 0u) {
        if (sensor_lambda_heater_seconds <
                Calibration_Scalar_J7_389_maksimalnoe_vremya_raboty_podogrevatelya_do_gotovnosti[0]) {
            ++sensor_lambda_heater_seconds;
        }
        if (sensor_lambda_heater_seconds
                >= Calibration_Scalar_J7_389_maksimalnoe_vremya_raboty_podogrevatelya_do_gotovnosti[0]) {
            sensor_lambda_ready = 0u;
            return;
        }
    }

    if (sensor_lambda_ready_window != 0u) {
        if (sensor_lambda_ready_delay != 0xFFu) {
            ++sensor_lambda_ready_delay;
        }
        if (sensor_lambda_ready_delay
                >= Calibration_Scalar_J7_388_zaderzhka_gotovnosti[0]) {
            sensor_lambda_ready = 1u;
        }
    } else {
        sensor_lambda_ready_delay = 0u;
        sensor_lambda_ready = 0u;
    }
}

uint8_t Sensor_Read_Knock(void)
{
    if (Sensors_CTP_HIP9011_Enabled() != 0u) {
        uint8_t adc_code;

        /* HIP9011 INTOUT подключён к P7.7; используем selector AN7 из J7ESA. */
        /* HAL возвращает старший байт выборки ADC, как и прямой запрос AN7. */
        adc_code = HAL_ADC_Read_Byte(OPENJ7_ADC_SELECTOR_HIP);
        if (g_hal_adc_foreground_byte_valid == 0u) {
            g_sensor_knock_raw = 0u;
            g_sensor_knock_valid = 0u;
            return g_sensor_knock_raw;
        }
        g_sensor_knock_raw = adc_code;
        g_sensor_knock_valid = 1u;
    } else {
        /* Без бита 5F00.7 остаётся вариант внешнего счётчика. */
        g_sensor_knock_valid = 0u;
    }
    return g_sensor_knock_raw;
}

uint8_t Sensor_Get_Coolant_Temperature_Code(void)
{
    /* Слот 3 закреплён за DTC ОЖ в update_dtc и EEPROM-таблице кодов. */
    if (g_dtc_list[OPENJ7_DTC_SLOT_COOLANT].code
            == OPENJ7_DTC_COOLANT_SENSOR
            && g_dtc_list[OPENJ7_DTC_SLOT_COOLANT].status
                == OPENJ7_DTC_STATUS_ACTIVE) {
        uint8_t index = Start_Get_Coolant_Fallback_Index();

        if (index >= Map_J7_499_raschetnaya_temperatura_pri_avarii_dtozh_COUNT) {
            index = Map_J7_499_raschetnaya_temperatura_pri_avarii_dtozh_COUNT - 1u;
        }
        return Map_J7_499_raschetnaya_temperatura_pri_avarii_dtozh[index];
    }

    if (g_sensor_coolant_valid == 0u
            || g_sensor_coolant_raw < 2u || g_sensor_coolant_raw > 253u) {
        return 90u;
    }

    uint8_t adc = g_sensor_coolant_raw;
    uint8_t index = (uint8_t)(adc >> 3);
    uint8_t remainder = (uint8_t)(adc & 0x07u);
    uint8_t value = Map_Coolant_ADC_Calibration_33[index];

    if (remainder != 0u) {
        uint8_t next = Map_Coolant_ADC_Calibration_33[index + 1u];
        uint8_t delta;
        uint16_t product;

        if (next >= value) {
            delta = (uint8_t)(next - value);
            product = (uint16_t)((uint16_t)delta * remainder + 4u);
            value = (uint8_t)(value + (uint8_t)(product >> 3));
        } else {
            delta = (uint8_t)(value - next);
            product = (uint16_t)((uint16_t)delta * remainder);
            value = (uint8_t)(value - (uint8_t)(product >> 3));
        }
    }

    /* The source TWAT conversion subtracts 0x14 and saturates at zero. */
    return value > 0x14u ? (uint8_t)(value - 0x14u) : 0u;
}

uint8_t Sensor_Get_Charge_Model_Temperature_Code(uint8_t coolant_code)
{
    uint8_t index = (uint8_t)(coolant_code / 5u);
    uint8_t fraction = (uint8_t)((coolant_code % 5u) * 0x33u);
    uint8_t value;
    uint8_t next;
    uint8_t delta;
    uint16_t product;

    if (index >= Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada_COUNT - 1u) {
        return Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada[
            Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada_COUNT - 1u];
    }

    value = Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada[index];
    if (fraction == 0u) {
        return value;
    }

    next = Map_J7_171_pereschet_tozh_dlya_modeli_tzaryada[index + 1u];
    if (next >= value) {
        delta = (uint8_t)(next - value);
        product = (uint16_t)((uint16_t)delta * fraction + 128u);
        return (uint8_t)(value + (uint8_t)(product >> 8));
    }

    delta = (uint8_t)(value - next);
    product = (uint16_t)((uint16_t)delta * fraction);
    return (uint8_t)(value - (uint8_t)(product >> 8));
}

#if defined(OPENJ7_ENABLE_TEST_API)
void Sensors_Set_Cam_Status(uint8_t configured, uint8_t valid)
{
    g_sensor_cam_input_configured = configured != 0u ? 1u : 0u;
    g_sensor_cam_input_valid = valid != 0u ? 1u : 0u;
    sensor_cam_reference_state = g_sensor_cam_input_valid;
    g_cam_sync_valid = 0u;

    /* Не терять sync при пропадании ДФ после запуска; состояние датчика
     * продолжает отдельно участвовать в диагностике P0340.
     */
    if (phase_is_synchronized() != 0u) {
        return;
    }

    if (g_sensor_cam_input_configured != 0u
            && g_sensor_cam_input_valid != 0u
            && (phase_start_immediate_enabled != 0u
                || phase_idle_active != 0u)) {
        sensor_sync_from_cam();
    } else if (g_sensor_cam_input_configured != 0u) {
        g_phase_state = OPENJ7_PHASE_WAIT_CAM;
    } else if (phase_sync_by_misfire_enabled != 0u) {
        g_phase_state = OPENJ7_PHASE_UNKNOWN;
    } else {
        g_phase_state = OPENJ7_PHASE_CRANK_ONLY;
    }
}

#endif

OPENJ7_BIT Sensors_Phase_Sync_Should_Cut_Cylinder(uint8_t cylinder)
{
    return (g_phase_sync_injector_cut != 0u
        && cylinder == g_phase_sync_cylinder) ? 1u : 0u;
}

uint16_t Sensors_Map_Firing_Order_Slots(uint8_t slot, uint8_t paired)
{
    uint8_t first;
    uint8_t second = 0xFFu;
    uint8_t paired_slots = (uint8_t)(OPENJ7_CYLINDER_COUNT / 2u);

    if (paired != 0u) {
        slot = (uint8_t)(slot % paired_slots);
        second = Sensors_Get_Firing_Order_Cylinder(
            (uint8_t)(slot + paired_slots));
    } else {
        slot = (uint8_t)(slot % OPENJ7_CYLINDER_COUNT);
    }
    first = Sensors_Get_Firing_Order_Cylinder(slot);
    return (uint16_t)(((uint16_t)second << 8) | first);
}

uint8_t Sensors_Get_Firing_Order_Cylinder(uint8_t slot)
{
#if defined(ROTARY_ENGINE)
    /* Карта каналов свечей не участвует в фазировании подачи топлива. */
    static OPENJ7_CODE_CONST const uint8_t injector_order[4] = {0u, 2u, 3u, 1u};
    return slot < 4u ? injector_order[slot] : 0xFFu;
#else
    uint8_t cylinder;

    if (slot >= OPENJ7_CYLINDER_COUNT) {
        return 0xFFu;
    }
    cylinder = Map_Firing_Order[slot];
    if (cylinder == 0u || cylinder > OPENJ7_CYLINDER_COUNT) {
        return 0xFFu;
    }
    return (uint8_t)(cylinder - 1u);
#endif
}

uint8_t Sensor_Read_Voltage(void)
{
    uint8_t adc_code = HAL_ADC_Read_Byte(OPENJ7_ADC_SELECTOR_VOLTAGE);

    if (g_hal_adc_foreground_byte_valid == 0u) {
        g_sensor_voltage_valid = 0u;
        return sensor_voltage_last_code;
    }
    sensor_voltage_last_code = adc_code;
    g_sensor_voltage_valid = 1u;
    return sensor_voltage_last_code;
}

void Sensor_Update_Heater_Voltage(uint16_t source_rpm_q)
{
    uint8_t raw = sensor_voltage_last_code;
    uint8_t filtered;
    uint8_t offset;
    uint8_t multiplier;
    uint8_t filter_coefficient;
    uint8_t rpm_index;
    uint16_t product;
    uint16_t coordinate;
    uint8_t decay_scale;
    uint16_t decay_high;
    uint16_t decay_low;
    uint16_t raw_component;
    uint8_t selected_voltage;

    if (heater_voltage_filter_initialized == 0u) {
        heater_voltage_filter_q8 = (uint16_t)raw << 8;
        heater_voltage_filter_initialized = 1u;
    } else {
        /* ASM: Q_next=floor(Q*(256-C)/256)+raw*C, C=CODE[0x5F6E]. */
        filter_coefficient =
            Calibration_Scalar_J7_501_koeffitsient_dinamicheskoy_korrektsii_uacc[0];
        if (filter_coefficient != 0u) {
            decay_scale = (uint8_t)(0u - filter_coefficient);
            decay_high = (uint16_t)(uint8_t)(heater_voltage_filter_q8 >> 8)
                * decay_scale;
            decay_low = (uint16_t)(uint8_t)heater_voltage_filter_q8
                * decay_scale;
            decay_low >>= 8;
            raw_component = (uint16_t)raw * filter_coefficient;
            heater_voltage_filter_q8 = (uint16_t)(
                decay_high + decay_low + raw_component);
        }
    }

    filtered = (uint8_t)(heater_voltage_filter_q8 >> 8);
    g_sensor_heater_voltage_code = filtered;
    if (source_rpm_q >= 988u) {
        rpm_index = 31u;
    } else {
        rpm_index = (uint8_t)((source_rpm_q + 4u) >> 5);
    }
    if (filtered < Calibration_Scalar_J7_471_minimalnoe_napryazhenie_bortovoy_seti[0]
            || filtered >= Calibration_Scalar_J7_472_maksimalnoe_napryazhenie_bortovoy_seti[0]) {
        selected_voltage = rpm_index
                < Calibration_Scalar_J7_504_granichnye_oboroty_vybora_napryazheniya_pri_oshibke[0]
            ? Calibration_Scalar_J7_502_napryazhenie_1_bortovoy_seti_pri_oshibke[0]
            : Calibration_Scalar_J7_503_napryazhenie_2_bortovoy_seti_pri_oshibke[0];
    } else {
        selected_voltage = filtered;
    }

    offset = Calibration_Scalar_J7_424_smeschenie_pri_kvantovanii_napryazheniya[0];
    multiplier = Calibration_Scalar_J7_425_koeffitsient_kvantovaniya_napryazheniya[0];
    selected_voltage = selected_voltage > offset
        ? (uint8_t)(selected_voltage - offset) : 0u;
    product = (uint16_t)selected_voltage * multiplier;
    coordinate = product >> 7;
    g_sensor_heater_voltage_coordinate = coordinate > 0xFFu
        ? 0xFFu : (uint8_t)coordinate;
}

void Sensors_Publish_RPM_Raw(uint16_t value)
{
#if defined(__SDCC)
    __critical {
        g_sensor_rpm_raw = value;
    }
#else
    uint8_t previous_ea = HAL_Interrupts_Save();

    g_sensor_rpm_raw = value;
    HAL_Interrupts_Restore(previous_ea);
#endif
}

uint16_t Sensor_Get_F94A_RPM(void)
{
#if defined(OPENJ7_SOFTWARE_BENCH)
    if (sensor_bench_override_active != 0u) {
        Sensors_Publish_RPM_Raw(g_sensor_rpm_bench_input);
        return g_sensor_rpm_bench_input;
    }
#endif
    /* RESET_0 делит 0x0F4240 (1 000 000) на захваченный интервал CC3. */
    uint16_t interval = Sensors_Get_DPKV_Interval();
    uint16_t rpm_raw;

    if (interval == 0u) {
        Sensors_Publish_RPM_Raw(0u);
        return 0u;
    }

    if (interval < 16u) {
        rpm_raw = 0xFFFFu;
    } else {
        rpm_raw = (uint16_t)(1000000UL / interval);
    }
    Sensors_Publish_RPM_Raw(rpm_raw);
    return rpm_raw;
}

#if defined(OPENJ7_SOFTWARE_BENCH)
uint8_t Sensors_Bench_Set_Input(uint8_t channel, uint16_t value)
{
    if (channel > OPENJ7_BENCH_INPUT_COOLANT
        || (channel != OPENJ7_BENCH_INPUT_RPM && value > 0xFFu)) {
        return 0u;
    }

    if (channel == OPENJ7_BENCH_INPUT_RPM) {
        g_sensor_rpm_bench_input = value;
        Sensors_Publish_RPM_Raw(value);
    } else if (channel == OPENJ7_BENCH_INPUT_THROTTLE) {
        sensor_bench_throttle = (uint8_t)value;
        g_sensor_throttle_raw = (uint8_t)value;
    } else {
        sensor_bench_coolant = (uint8_t)value;
        g_sensor_coolant_raw = (uint8_t)value;
    }
    sensor_bench_override_active = 1u;
    return 1u;
}
#endif

void Sensors_DPKV_Process_Timeout(void)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_DEBUG)
    return;
#else
    if (dpkv_timeout != 1u || SENSOR_EX6 == 0u || SENSOR_IEX6 != 0u) {
        return;
    }
#if defined(__SDCC)
    __critical {
        /* Повторная проверка закрывает гонку с фронтом/Timer-1. */
        if (dpkv_timeout == 1u && SENSOR_IEX6 == 0u) {
            SENSOR_EX6 = 0u;
            SENSOR_IEN2 &= (uint8_t)~SENSOR_IEN2_ECMP;
        }
    }
#else
    {
        uint8_t previous_ea = HAL_Interrupts_Save();
        if (dpkv_timeout == 1u && SENSOR_IEX6 == 0u) {
            SENSOR_EX6 = 0u;
            SENSOR_IEN2 &= (uint8_t)~SENSOR_IEN2_ECMP;
        }
        HAL_Interrupts_Restore(previous_ea);
    }
#endif
    /* Очистка регистров Compare и состояния захвата длинная, поэтому она
     * выполняется после восстановления EA. EX6/ECMP уже замаскированы. */
    if (SENSOR_EX6 == 0u) {
        HAL_Crank_Signal_Lost();
        Sensors_Reset_RPM_State();
        SENSOR_EX6 = 1u;
    }
#endif
}

