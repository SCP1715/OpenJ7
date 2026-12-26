#include "diagnostics.h"
#include "cutoff.h"
#include "calibration.h"
#include "calibration_data.h"
#include "boost.h"
#include "eeprom_24lc04.h"
#include "eeprom_store.h"
#include "fan.h"
#include "fuel.h"
#include "gtc.h"
#include "heater.h"
#include "hal.h"
#include "idle.h"
#include "ignition.h"
#include "knock.h"
#include "lambda.h"
#include "olt.h"
#include "openj7/pressure_axis_coordinate.h"
#include "openj7/maf_fallback_fill.h"
#include "openj7/ccu_event_value.h"
#include "pump.h"
#include "purge.h"
#include "sensors.h"
#include "sensors_config.h"
#include "start.h"
#if defined(OPENJ7_TEST_STACK_GUARD) && defined(OPENJ7_TEST_DTC_MASK)
#include "../tests/dtc_flag_fixture.h"
static OPENJ7_XDATA uint8_t stack_guard_test_byte_index;
static OPENJ7_XDATA uint8_t stack_guard_test_bit_index;
static OPENJ7_XDATA uint8_t stack_guard_test_dtc_slot;
static OPENJ7_XDATA uint8_t stack_guard_test_category;
static OPENJ7_XDATA uint8_t stack_guard_test_cylinder;
static OPENJ7_XDATA uint8_t stack_guard_test_bit_position;
static OPENJ7_XDATA uint8_t stack_guard_test_slot;
static OPENJ7_XDATA uint8_t stack_guard_test_mask_byte;
static OPENJ7_XDATA uint8_t stack_guard_test_status;
static OPENJ7_XDATA uint8_t stack_guard_test_expected;
#endif
#if defined(OPENJ7_XRAM_BOOTLOADER)
#include "xram_bootloader.h"
#endif

#if defined(__SDCC) || defined(__C51__)
#define OPENJ7_STACK_CANARY_FIRST \
    (*(volatile OPENJ7_IDATA uint8_t *)0xFEu)
#define OPENJ7_STACK_CANARY_SECOND \
    (*(volatile OPENJ7_IDATA uint8_t *)0xFFu)
#else
static volatile uint8_t openj7_stack_canary[2];
#define OPENJ7_STACK_CANARY_FIRST openj7_stack_canary[0]
#define OPENJ7_STACK_CANARY_SECOND openj7_stack_canary[1]
#endif

#if defined(OPENJ7_XSTACK_CANARY_ADDRESS)
#define OPENJ7_XSTACK_CANARY_FIRST \
    (*(volatile OPENJ7_XDATA uint8_t *)OPENJ7_XSTACK_CANARY_ADDRESS)
#define OPENJ7_XSTACK_CANARY_SECOND \
    (*(volatile OPENJ7_XDATA uint8_t *)(OPENJ7_XSTACK_CANARY_ADDRESS + 1u))
#endif

#if defined(OPENJ7_XSTACK_CANARY_ADDRESS)
#define OPENJ7_STACK_GUARD_INITIALIZE() do { \
    OPENJ7_STACK_CANARY_FIRST = 0xDEu; \
    OPENJ7_STACK_CANARY_SECOND = 0xADu; \
    OPENJ7_XSTACK_CANARY_FIRST = 0xDEu; \
    OPENJ7_XSTACK_CANARY_SECOND = 0xADu; \
} while (0)
#else
#define OPENJ7_STACK_GUARD_INITIALIZE() do { \
    OPENJ7_STACK_CANARY_FIRST = 0xDEu; \
    OPENJ7_STACK_CANARY_SECOND = 0xADu; \
} while (0)
#endif

#if defined(OPENJ7_TEST_STACK_GUARD)
static void stack_guard_init(void)
{
    OPENJ7_STACK_GUARD_INITIALIZE();
}
#else
#define stack_guard_init() OPENJ7_STACK_GUARD_INITIALIZE()
#endif

static uint8_t stack_guard_check(void)
{
    if (OPENJ7_STACK_CANARY_FIRST != 0xDEu
            || OPENJ7_STACK_CANARY_SECOND != 0xADu
#if defined(OPENJ7_XSTACK_CANARY_ADDRESS)
            || OPENJ7_XSTACK_CANARY_FIRST != 0xDEu
            || OPENJ7_XSTACK_CANARY_SECOND != 0xADu
#endif
    ) {
        g_stack_overflow = 1u;
        return 0u;
    }
    return 1u;
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
static OPENJ7_XDATA Fuel_Source_Inputs smoke_fuel_inputs;
static OPENJ7_XDATA Fuel_Injection_Inputs smoke_injector_inputs;

static void smoke_advance_starter_seconds(uint8_t seconds, uint16_t rpm)
{
    while (seconds != 0u) {
        uint8_t periods = 50u;
        while (periods != 0u) {
            HAL_Smoke_Advance_Timer2(periods > 33u ? 3334u : 3333u);
            Start_Update_Starter_State(rpm, 1u);
            --periods;
        }
        --seconds;
    }
}

static void smoke_advance_starter_20ms(uint8_t periods, uint16_t rpm)
{
    while (periods != 0u) {
        HAL_Smoke_Advance_Timer2(3334u);
        Start_Update_Starter_State(rpm, 1u);
        --periods;
    }
}
#elif !defined(OPENJ7_TEST_OLT) && !defined(OPENJ7_TEST_EEPROM) \
    && !defined(OPENJ7_TEST_BENCH) && !defined(OPENJ7_TEST_CUTOFF) \
    && !defined(OPENJ7_TEST_PHASE) && !defined(OPENJ7_TEST_PUMP) \
    && !defined(OPENJ7_TEST_STACK_GUARD)
/* Снимки используются только главным циклом, поэтому допускают DATA. */
static uint16_t production_rpm_value;
static uint8_t production_rpm_coordinate;
static uint8_t production_rpm_index32;
static OPENJ7_XDATA uint8_t production_eeprom_save_delay;
static uint8_t production_throttle_for_map;
static uint8_t production_coolant_index;
static uint8_t production_coolant_code;
static OPENJ7_XDATA uint8_t production_charge_temp_code;
static uint8_t production_air_temp_code;
static uint8_t production_pressure_coordinate;
static uint16_t production_pressure_base;
static OPENJ7_XDATA uint16_t production_maf_fallback_fill;
static OPENJ7_XDATA uint8_t production_maf_fallback_valid;
#endif

#if defined(OPENJ7_TEST_PHASE)
static OPENJ7_XDATA uint16_t phase_smoke_capture;
static OPENJ7_XDATA uint8_t phase_smoke_iteration;
static OPENJ7_XDATA uint8_t phase_smoke_end;
static OPENJ7_XDATA uint8_t phase_smoke_expected;
static OPENJ7_XDATA uint8_t phase_smoke_shift;
static OPENJ7_XDATA uint8_t phase_smoke_failure;
static OPENJ7_XDATA uint16_t phase_smoke_rpm;
static OPENJ7_XDATA uint16_t phase_smoke_ticks;
static OPENJ7_CODE_CONST const uint8_t phase_smoke_vectors[] = {
    0x03u, 0x52u, 0x01u, 0xA1u, 2u,
    0x0Fu, 0xA0u, 0x00u, 0xFAu, 6u,
    0x04u, 0xB0u, 0x05u, 0x36u, 9u,
    0x17u, 0x70u, 0x06u, 0x83u, 60u,
    0x17u, 0x70u, 0x1Au, 0x0Bu, 0u,
    0u, 0u, 0xFFu, 0xFFu, 0u,
    0xFFu, 0xFFu, 0u, 1u, 0u,
    0xFFu, 0xFFu, 0u, 16u, 0u,
    0xFFu, 0xFFu, 0xFFu, 0xFFu,
#if defined(OPENJ7_MAP_7650_RPM) || defined(OPENJ7_MAP_7470_RPM)
    8u,
#else
    50u,
#endif
};
static uint8_t phase_smoke_check(void)
{
    g_injector_pulse_ticks = 0u;
    Fuel_Update_Injection_Phase(phase_smoke_rpm);
    phase_smoke_end = g_injection_phase_target;
    g_injector_pulse_ticks = phase_smoke_ticks;
    Fuel_Update_Injection_Phase(phase_smoke_rpm);
#if defined(OPENJ7_INJECTION_CONVENTION_EOI)
    phase_smoke_expected = phase_smoke_end >= phase_smoke_shift
        ? (uint8_t)(phase_smoke_end - phase_smoke_shift)
        : (uint8_t)(phase_smoke_end + 120u - phase_smoke_shift);
    if (g_injection_phase_target != phase_smoke_expected) {
        phase_smoke_failure = 0x21u;
        return 1u;
    }
#else
    if (g_injection_phase_target != phase_smoke_end) {
        phase_smoke_failure = 0x22u;
        return 1u;
    }
#endif
    return 0u;
}
#if defined(OPENJ7_INJECTION_CONVENTION_EOI)
#define OPENJ7_PHASE_SMOKE_CASE(rpm_value, ticks_value, expected_shift) \
    do { \
        phase_smoke_rpm = rpm_value; \
        phase_smoke_ticks = ticks_value; \
        phase_smoke_shift = expected_shift; \
        if (phase_smoke_check() != 0u) { \
            return 1; \
        } \
    } while (0)
#else
#define OPENJ7_PHASE_SMOKE_CASE(rpm_value, ticks_value, expected_shift) \
    do { \
        phase_smoke_rpm = rpm_value; \
        phase_smoke_ticks = ticks_value; \
        if (phase_smoke_check() != 0u) { \
            return 1; \
        } \
    } while (0)
#endif
#endif

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_EEPROM) && !defined(OPENJ7_TEST_BENCH) \
    && !defined(OPENJ7_TEST_CUTOFF) && !defined(OPENJ7_TEST_PHASE) \
    && !defined(OPENJ7_TEST_PUMP) && !defined(OPENJ7_TEST_STACK_GUARD) \
    && !defined(OPENJ7_SMOKE_TEST) && !defined(OPENJ7_DEBUG)
/* Ноль до первой выборки, затем 1 (выключено) или 2 (включено). */
static OPENJ7_XDATA uint8_t production_ignition_state;

static void production_observe_ignition_off(void)
{
    uint8_t state = g_sensor_poweroff_pending ? 1u : 2u;
    uint8_t previous = production_ignition_state;

    production_ignition_state = state;
    if (previous == 0u || previous == state) {
        return;
    }
    if (state == 1u) {
        Lambda_Reset_Learning_Inhibit();
        Idle_Begin_Engine_Stop_Synchronization();
    } else {
        Idle_Cancel_Engine_Stop_Synchronization();
    }
}
#endif

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_EEPROM) && !defined(OPENJ7_TEST_BENCH) \
    && !defined(OPENJ7_TEST_CUTOFF) && !defined(OPENJ7_TEST_PHASE) \
    && !defined(OPENJ7_TEST_PUMP) && !defined(OPENJ7_TEST_STACK_GUARD) \
    && !defined(OPENJ7_SMOKE_TEST) && !defined(OPENJ7_DEBUG)
static uint8_t production_throttle_open;
#endif

#if defined(OPENJ7_TEST_STACK_GUARD) && defined(__SDCC)
static uint8_t int6_context_probe(void) __naked
{
    /* CALL/RETI в uCsim проверяет сохранение bank-0, PSW и BIT_BANK;
     * внешние прерывания выключены, чтобы измерять именно этот контекст. */
    __asm
        clr 0xAF
        push 0x2F
        mov 0x2F,#0x5A
        mov r0,#0x11
        mov r1,#0x22
        mov r2,#0x33
        mov r3,#0x44
        mov r4,#0x55
        mov r5,#0x66
        mov r6,#0x77
        mov r7,#0x88
        mov b,#0xAA
        mov dptr,#0x1234
        mov a,#0x35
        mov psw,#0xC4
        lcall _Sensors_INT6_ISR
        push acc
        mov a,psw
        anl a,#0xFE
        cjne a,#0xC4,00181$
        pop acc
        cjne a,#0x35,00182$
        cjne r0,#0x11,00182$
        cjne r1,#0x22,00182$
        cjne r2,#0x33,00182$
        cjne r3,#0x44,00182$
        cjne r4,#0x55,00182$
        cjne r5,#0x66,00182$
        cjne r6,#0x77,00182$
        cjne r7,#0x88,00182$
        mov a,b
        cjne a,#0xAA,00182$
        mov a,dpl
        cjne a,#0x34,00182$
        mov a,dph
        cjne a,#0x12,00182$
        mov a,0x2F
        cjne a,#0x5A,00182$
        mov dpl,#0
        sjmp 00183$
    00181$:
        pop acc
    00182$:
        mov dpl,#1
    00183$:
        pop 0x2F
        ret
    __endasm;
}
#endif

int main(void)
{
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    uint8_t capture_update;
    uint8_t i;
    uint8_t map_dtc_found;
    uint8_t active_deadline_count;
    uint8_t expected_coil_mask;
    uint16_t synthetic_capture;
    uint16_t first_deadline;

    HAL_Init();
    Diagnostics_Init();
    Sensors_Init();
    Fuel_Init();
    Lambda_Init();
    Gtc_Init();
    Knock_Init();
    Idle_Init();
    Start_Init();
    Cutoff_Init();
    Boost_Init();
    /* Проверяем перенесённый порядок WGDC до тестов, требующих C509 INT6. */
    g_knock_retard[0] = 0u;
    g_knock_retard[1] = 0u;
    g_knock_retard[2] = 0u;
    g_knock_retard[3] = 0u;
    Boost_Set_Inputs(0xF0u, 178u, 0u, 0u, 0u);
    Boost_Calculate();
    if (g_wgdc_duty == 0u || g_boost_target_raw == 0u) {
        while (1) {
        }
    }
    {
        uint8_t low_throttle_duty = g_wgdc_duty;

        Boost_Set_Inputs(0xF0u, 255u, 0u, 0u, 0u);
        Boost_Calculate();
        if (g_wgdc_duty <= low_throttle_duty) {
            while (1) {
            }
        }
        g_knock_retard[0] = 31u;
        g_knock_retard[1] = 31u;
        g_knock_retard[2] = 31u;
        g_knock_retard[3] = 31u;
        low_throttle_duty = g_wgdc_duty;
        Boost_Calculate();
        if (g_wgdc_duty >= low_throttle_duty) {
            while (1) {
            }
        }
        g_knock_retard[0] = 0u;
        g_knock_retard[1] = 0u;
        g_knock_retard[2] = 0u;
        g_knock_retard[3] = 0u;
    }
    if (OLT_Smoke_Check() == 0u) {
        while (1) {
        }
    }
    if (OLT_Bench_Smoke_Check() == 0u) {
        while (1) {
        }
    }
    Phase_Sync_Init(0u, 1u, 0u);
    if (g_phase_sync_active != 0u
            || Sensors_Phase_Sync_Should_Cut_Cylinder(
                Sensors_Get_Firing_Order_Cylinder(0u)) != 0u) {
        while (1) {
        }
    }
    Idle_Set_Mode_Active(1u);
    Sensors_Set_Idle_Active(g_idle_mode_active, 0u);
    if (g_phase_sync_active == 0u
            || Sensors_Phase_Sync_Should_Cut_Cylinder(
                Sensors_Get_Firing_Order_Cylinder(0u)) == 0u) {
        while (1) {
        }
    }
    synthetic_capture = 0x1000u;
    Sensors_Smoke_Trigger_Capture(synthetic_capture);
    for (i = 0u; i < 3u; ++i) {
        synthetic_capture = (uint16_t)(synthetic_capture + 100u);
        Sensors_Smoke_Trigger_Capture(synthetic_capture);
    }
    synthetic_capture = (uint16_t)(synthetic_capture + 300u);
    Sensors_Smoke_Trigger_Capture(synthetic_capture);
    for (i = 0u; i < 8u; ++i) {
        synthetic_capture = (uint16_t)(synthetic_capture + 100u);
        Sensors_Smoke_Trigger_Capture(synthetic_capture);
    }
    synthetic_capture = (uint16_t)(synthetic_capture + 160u);
    Sensors_Smoke_Trigger_Capture(synthetic_capture);
    if (g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE
            || g_phase_sync_active != 0u
            || g_phase_sync_injector_cut != 0u
            || g_phase_index != 0u) {
        while (1) {
        }
    }

    /* Без разрешения и без ДФ остаётся только crank-only/pair mode. */
    Sensors_Init();
    Phase_Sync_Init(0u, 0u, 0u);
    Idle_Set_Mode_Active(1u);
    Sensors_Set_Idle_Active(g_idle_mode_active, 0u);
    if (g_phase_state != OPENJ7_PHASE_CRANK_ONLY
            || g_phase_sync_active != 0u) {
        while (1) {
        }
    }

    /* Без «Пуска в фазированном режиме» валидный ДФ ждёт выхода на ХХ. */
    Sensors_Init();
    Phase_Sync_Init(1u, 1u, 0u);
    Sensors_Set_Cam_Status(1u, 1u);
    if (g_phase_state != OPENJ7_PHASE_WAIT_CAM) {
        while (1) {
        }
    }
    Idle_Set_Mode_Active(1u);
    Sensors_Set_Idle_Active(g_idle_mode_active, 0u);
    if (g_phase_state != OPENJ7_PHASE_SYNCED_CAM) {
        while (1) {
        }
    }

    /* Отказ ДФ после синхронизации оставляет фазу защёлкнутой. */
    Sensors_Set_Cam_Status(1u, 0u);
    Sensors_Publish_RPM_Raw(600u);
    Diagnostics_Process();
    Sensors_Set_Idle_Active(1u, 1u);
    if (g_phase_state != OPENJ7_PHASE_SYNCED_CAM
            || g_phase_sync_active != 0u
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_CAM_SENSOR) == 0u) {
        while (1) {
        }
    }

    /* После перезапуска активная P0340 разрешает fallback только на ХХ. */
    Sensors_Init();
    Phase_Sync_Init(1u, 1u, 0u);
    Sensors_Set_Cam_Status(1u, 0u);
    Sensors_Publish_RPM_Raw(600u);
    Diagnostics_Process();
    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_CAM_SENSOR) == 0u) {
        while (1) {
        }
    }
    Sensors_Set_Idle_Active(0u, 1u);
    if (g_phase_sync_active != 0u) {
        while (1) {
        }
    }
    Idle_Set_Mode_Active(1u);
    Sensors_Set_Idle_Active(g_idle_mode_active, 1u);
    if (g_phase_sync_active == 0u
            || Sensors_Phase_Sync_Should_Cut_Cylinder(
                Sensors_Get_Firing_Order_Cylinder(0u)) == 0u) {
        while (1) {
        }
    }
    synthetic_capture = 0x1000u;
    Sensors_Smoke_Trigger_Capture(synthetic_capture);
    for (i = 0u; i < 3u; ++i) {
        synthetic_capture = (uint16_t)(synthetic_capture + 100u);
        Sensors_Smoke_Trigger_Capture(synthetic_capture);
    }
    synthetic_capture = (uint16_t)(synthetic_capture + 300u);
    Sensors_Smoke_Trigger_Capture(synthetic_capture);
    for (i = 0u; i < 8u; ++i) {
        synthetic_capture = (uint16_t)(synthetic_capture + 100u);
        Sensors_Smoke_Trigger_Capture(synthetic_capture);
    }
    synthetic_capture = (uint16_t)(synthetic_capture + 160u);
    Sensors_Smoke_Trigger_Capture(synthetic_capture);
    Diagnostics_Process();
    if (g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_CAM_SENSOR) == 0u) {
        while (1) {
        }
    }

    /* Запрет fallback при активной ошибке и немедленный старт — разные gates. */
    Sensors_Init();
    Phase_Sync_Init(1u, 0u, 0u);
    Sensors_Set_Cam_Status(1u, 0u);
    Sensors_Publish_RPM_Raw(600u);
    Diagnostics_Process();
    Sensors_Set_Idle_Active(1u, 1u);
    if (g_phase_state != OPENJ7_PHASE_WAIT_CAM
            || g_phase_sync_active != 0u) {
        while (1) {
        }
    }
    Sensors_Init();
    Phase_Sync_Init(1u, 1u, 1u);
    Sensors_Set_Cam_Status(1u, 1u);
    if (g_phase_state != OPENJ7_PHASE_SYNCED_CAM) {
        while (1) {
        }
    }

    Idle_Set_Mode_Active(0u);
    Sensors_Init();
    Idle_Set_Mode_Active(0u);
    Phase_Sync_Init(Sensors_CTP_Has_Phase_Input(),
        Sensors_CTP_Sync_Phase_By_Misfire_Enabled(),
        Sensors_CTP_Phased_Start_Enabled());
    HAL_Compare_Init();
    Sensors_Set_Smoke_Inputs(128u, 0u, 128u, 0xA000u);
    g_sensor_rpm_bench_input = 850u;
    Sensors_Smoke_Trigger_Capture(0xA000u);
    capture_update = Sensors_Take_DPKV_Update();
    if (capture_update == 0u || Sensors_Take_DPKV_Update() != 0u) {
        while (1) {
        }
    }
    g_sensor_throttle_raw = Sensor_Read_Throttle();
    g_sensor_map_raw = Sensor_Read_MAP();
    g_sensor_coolant_raw = Sensor_Read_Coolant();
    (void)Sensor_Get_F94A_RPM();
    g_sensor_throttle_raw = 0u;
    g_sensor_coolant_raw = 0u;
    Sensors_Publish_RPM_Raw(1600u);
    Cutoff_Init();
    g_overrev_cut_active = 1u;
    if (Cutoff_Requires_Global_Injector_Cut() == 0u
            || Cutoff_Is_Cylinder_Cut(
                Sensors_Get_Firing_Order_Cylinder(0u), 0u) != 0u) {
        while (1) {
        }
    }
    g_overrev_cut_active = 0u;
    Cutoff_Calculate();
    for (i = 0u; i < 100u && g_decel_cut_active == 0u; ++i) {
        Cutoff_Notify_20ms_Tick();
    }
    Cutoff_Calculate();
    if (g_decel_cut_active == 0u || g_decel_cut_stage != 1u
            || g_fuel_cut_active == 0u
            || Cutoff_Is_Cylinder_Cut(
                Sensors_Get_Firing_Order_Cylinder(0u), 0u) == 0u
            || Cutoff_Is_Cylinder_Cut(
                Sensors_Get_Firing_Order_Cylinder(1u), 0u) != 0u) {
        while (1) {
        }
    }
    g_phase_index = 1u;
    Cutoff_Calculate();
    g_phase_index = 2u;
    Cutoff_Calculate();
    g_phase_index = 3u;
    Cutoff_Calculate();
    g_phase_index = 0u;
    Cutoff_Calculate();
    if (g_decel_cut_stage != 2u
            || Cutoff_Is_Cylinder_Cut(
                Sensors_Get_Firing_Order_Cylinder(1u), 0u) == 0u) {
        while (1) {
        }
    }
    g_sensor_throttle_raw = 1u;
    Cutoff_Calculate();
    if (g_decel_cut_active != 0u || g_fuel_cut_active != 0u) {
        while (1) {
        }
    }

    smoke_fuel_inputs.options_5f02 = 0u;
    smoke_fuel_inputs.runtime_speed_q4 = 0x32u;
    smoke_fuel_inputs.rpm = 50u;
    smoke_fuel_inputs.psm_q4 = 0x10u;
    smoke_fuel_inputs.pressure_base_low = 0xD0u;
    smoke_fuel_inputs.pressure_base_high = 0x07u;
    smoke_fuel_inputs.throttle_raw = 0u;
    smoke_fuel_inputs.pressure_coordinate = 0x20u;
    smoke_fuel_inputs.air_temp_current = 0x30u;
    smoke_fuel_inputs.air_temp_target = 0x60u;
    smoke_fuel_inputs.air_temp_previous_filter = 0x20u;
    smoke_fuel_inputs.coolant_curve_index = 0x20u;
    smoke_fuel_inputs.coolant_curve_fraction = 0x20u;
    smoke_fuel_inputs.previous_fill_low = 0u;
    smoke_fuel_inputs.previous_fill_high = 0u;
    smoke_fuel_inputs.temp_filter_q8 = 0xE5u;
    smoke_fuel_inputs.normal_fill_filter_q8 = 0xE6u;
    smoke_fuel_inputs.idle_fill_filter_q8 = 0x40u;
    smoke_fuel_inputs.idle_filter_selected = 0u;
    /* F82E=628 даёт MOD00 FF48=130 при интервале 2415; впрыск всё равно
     * должен получать полный 16-битный F82E, а не нормализованный FF48. */
    smoke_fuel_inputs.crank_interval = 0x096Fu;
    smoke_fuel_inputs.capture_mode = 0u;
    Fuel_Set_Source_Inputs(&smoke_fuel_inputs);
    smoke_injector_inputs.request_before_static_scale = 0x4000u;
    smoke_injector_inputs.rpm_q4 = 0x57u;
    smoke_injector_inputs.gbc_q4 = 0x86u;
    smoke_injector_inputs.voltage_q4 = 0x87u;
    smoke_injector_inputs.paired_mode = 1u;
    smoke_injector_inputs.injector_disabled = 0u;
    Fuel_Set_Injection_Inputs(&smoke_injector_inputs);
    Fuel_Calculate();
    if (g_fuel_combined_fill != 0x02BBu
        || g_fuel_filtered_fill != 0x0274u
        || g_fuel_derived_fill != 0x0104u
        || g_fuel_test_base_request != 0x0274u
        || g_injector_static_scaled_value != 226u
        || g_injector_final_value != 313u
        || g_injector_pulse_ticks != 417u
        || g_injector_deadline == 0u) {
        while (1) {
        }
    }

    Ignition_Set_Source_Inputs(0u, 0u, 0x50u, 0x20u,
        0u, 1u, 1u, 0u);
    Ignition_Set_Temperature_Inputs(10u, 20u, 1u);
    Ignition_Set_Dwell_Inputs(0x57u, 0x87u, 0u);
    Ignition_Calculate();
    if (g_ignition_raw_map_value == 0u
        || g_ignition_correction_f802 != 14u
        || g_ignition_dwell_raw_value == 0u
        || g_ignition_dwell_ticks == 0u
        || g_ignition_advance_ticks != 0u
        || g_ignition_deadline != 0u) {
        while (1) {
        }
    }

    Lambda_Set_Inputs(0u, 0u, 0u, 0u, 147u, 1u, 1u);
    Lambda_Calculate();
    if (g_lambda_target_raw != 0x80u
        || Lambda_Get_Correction() != 4
        || Lambda_Apply_Fuel_Correction(100u) != 104u) {
        while (1) {
        }
    }

    g_phase_index = 0u;
    g_teeth_counter = 23u;
    Knock_Set_Rpm_Index(15u);
    Knock_Notify_Event(0x01u);
    Knock_Process();
    if (Knock_Get_Retard(0u) != 4u) {
        while (1) {
        }
    }
    for (i = 0u; i < 50u; ++i) {
        Knock_Request_Cycle_Update();
        Knock_Process();
    }
    if (Knock_Get_Retard(0u) != 3u) {
        while (1) {
        }
    }

    Start_Init();
    Start_Set_Inputs(50u, 10u, 12u, 50u);
    Start_Update_Starter_State(50u, 0u);
    Start_Calculate();
    if (Start_Is_Active() == 0u || g_start_fuel_request == 0u
        || g_start_idle_position == 0u || g_start_ignition_raw == 0) {
        while (1) {
        }
    }
    {
        uint16_t release_rpm = (uint16_t)
            Map_J7_447_oboroty_otklyucheniya_startera[10] * 10u;

        Start_Set_Inputs(release_rpm, 10u, 12u, 50u);
        Start_Update_Starter_State(release_rpm, 0u);
        smoke_advance_starter_20ms(24u, release_rpm);
        if (g_start_starter_active == 0u) {
            while (1) {
            }
        }
        smoke_advance_starter_20ms(1u, release_rpm);
        if (g_start_starter_active != 0u || Start_Is_Cranking() != 0u
            || Start_Get_State() != OPENJ7_START_RUN) {
            while (1) {
            }
        }
    }

    Start_Set_Inputs(50u, 10u, 12u, 50u);
    Start_Update_Starter_State(50u, 0u);
    smoke_advance_starter_20ms(24u, 50u);
    if (g_start_starter_active != 0u) {
        while (1) {
        }
    }
    smoke_advance_starter_20ms(1u, 50u);
    if (Start_Is_Cranking() == 0u || g_start_starter_active == 0u) {
        while (1) {
        }
    }

    smoke_advance_starter_seconds(
        Map_J7_446_maksimalnoe_vremya_raboty_startera[10], 50u);
    if (g_start_starter_active != 0u) {
        while (1) {
        }
    }
    smoke_advance_starter_seconds(
        (uint8_t)(Map_J7_446_maksimalnoe_vremya_raboty_startera[10] - 1u),
        50u);
    if (g_start_starter_active != 0u) {
        while (1) {
        }
    }
    smoke_advance_starter_seconds(1u, 50u);
    if (g_start_starter_active == 0u) {
        while (1) {
        }
    }

    Sensors_Publish_RPM_Raw((uint16_t)
        Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska[0]
        * OPENJ7_LIMIT_RPM_PER_COUNT + 1u);
    Cutoff_Calculate();
    if (g_fuel_cut_active == 0u) {
        while (1) {
        }
    }
    Fuel_Calculate();
    if (g_injector_pulse_ticks != 0u) {
        while (1) {
        }
    }
    Sensors_Publish_RPM_Raw((uint16_t)(g_sensor_rpm_raw - 1u));
    Cutoff_Calculate();
    if (g_fuel_cut_active != 0u) {
        while (1) {
        }
    }
    Fuel_Calculate();
    if (g_injector_pulse_ticks == 0u) {
        while (1) {
        }
    }

    g_diagnostic_second_tick = 0u;
    g_sensor_map_raw = 0u;
    Diagnostics_Process();
    map_dtc_found = 0u;
    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == 0x0105u
            && g_dtc_list[i].status == OPENJ7_DTC_STATUS_ACTIVE) {
            map_dtc_found = 1u;
        }
    }
    if (map_dtc_found == 0u) {
        while (1) {
        }
    }
    g_sensor_map_raw = 0x80u;
    Diagnostics_Process();
    map_dtc_found = 0u;
    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == 0x0105u
            && g_dtc_list[i].status == OPENJ7_DTC_STATUS_STORED
            && g_dtc_list[i].age == 0xFFu) {
            map_dtc_found = 1u;
        }
    }
    if (map_dtc_found == 0u) {
        while (1) {
        }
    }
    g_diagnostic_second_tick = 1u;
    Diagnostics_Process();
    map_dtc_found = 0u;
    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == 0x0105u
            && g_dtc_list[i].status == OPENJ7_DTC_STATUS_STORED
            && g_dtc_list[i].age == 0xFEu) {
            map_dtc_found = 1u;
        }
    }
    if (map_dtc_found == 0u) {
        while (1) {
        }
    }
    Diagnostics_Process();
    map_dtc_found = 0u;
    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == 0x0105u
            && g_dtc_list[i].status == OPENJ7_DTC_STATUS_STORED
            && g_dtc_list[i].age == 0xFEu) {
            map_dtc_found = 1u;
        }
    }
    if (map_dtc_found == 0u) {
        while (1) {
        }
    }
    g_diagnostic_second_tick = 0u;
    Diagnostics_Process();
    Diagnostics_Set_Throttle_Fault(1u);
    Diagnostics_Process();
    map_dtc_found = 0u;
    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if (g_dtc_list[i].code == 0x0120u
            && g_dtc_list[i].status == OPENJ7_DTC_STATUS_ACTIVE) {
            map_dtc_found = 1u;
        }
    }
    if (map_dtc_found == 0u) {
        while (1) {
        }
    }

    g_sensor_coolant_raw = 0u;
    g_sensor_air_temp_raw = 0u;
    g_sensor_air_temp_valid = 1u;
    g_start_starter_active = 1u;
    Sensors_Publish_RPM_Raw(501u);
    Sensors_Set_Cam_Status(1u, 0u);
    Diagnostics_Process();
    map_dtc_found = 0u;
    for (i = 0u; i < OPENJ7_DTC_CAPACITY; ++i) {
        if ((g_dtc_list[i].code == 0x0115u
                || g_dtc_list[i].code == 0x0110u
                || g_dtc_list[i].code == 0x0335u
                || g_dtc_list[i].code == 0x0340u)
            && g_dtc_list[i].status == OPENJ7_DTC_STATUS_ACTIVE) {
            ++map_dtc_found;
        }
    }
    if (map_dtc_found != 4u) {
        while (1) {
        }
    }

    Sensors_Publish_RPM_Raw(850u);
    Idle_Set_Mode_Active(1u);
    Idle_Calculate();
    if (g_idle_steps == 0u || g_idle_target_rpm_raw == 0u) {
        while (1) {
        }
    }
#if defined(OPENJ7_SCHEDULER_ENABLE)
    HAL_Schedule_Events();
    active_deadline_count = 0u;
    first_deadline = 0u;
    for (i = 0u; i < 4u; ++i) {
        if (g_injector_compare_deadlines[i] != 0u) {
            if (active_deadline_count == 0u) {
                first_deadline = g_injector_compare_deadlines[i];
            } else if (g_injector_compare_deadlines[i] != first_deadline) {
                active_deadline_count = 0xFFu;
            }
            if (active_deadline_count != 0xFFu) {
                ++active_deadline_count;
            }
        }
    }
    if (active_deadline_count != 2u) {
        while (1) {
        }
    }
    active_deadline_count = 0u;
    for (i = 0u; i < 4u; ++i) {
        if (g_ignition_compare_deadlines[i] != 0u) {
            ++active_deadline_count;
        }
    }
    if (active_deadline_count != 0u) {
        while (1) {
        }
    }
#if defined(OPENJ7_CCU_OUTPUTS)
    HAL_Smoke_Advance_Timer2(g_ignition_advance_ticks);
    HAL_Compare_Service();
    expected_coil_mask = 0u;
    for (i = 0u; i < 4u; ++i) {
        if (g_ignition_compare_deadlines[i] != 0u) {
            expected_coil_mask |= (uint8_t)(1u << i);
        }
    }
    if (HAL_Smoke_Coil_Active_Mask() != expected_coil_mask) {
        while (1) {
        }
    }
#endif
    HAL_Compare_Service();
#endif
    for (;;) {
        HAL_Smoke_Advance_Timer2(1u);
        HAL_Compare_Service();
    }
#elif defined(OPENJ7_TEST_OLT) || defined(OPENJ7_TEST_EEPROM) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_TEST_CUTOFF) \
    || defined(OPENJ7_TEST_PHASE) || defined(OPENJ7_TEST_PUMP) \
    || defined(OPENJ7_TEST_STACK_GUARD)
    static OPENJ7_XDATA uint8_t result;

    HAL_Init();
    Diagnostics_Init();
#if defined(OPENJ7_TEST_BENCH)
    Sensors_Init();
#endif
#if defined(OPENJ7_TEST_OLT) || defined(OPENJ7_TEST_BENCH)
    result = OLT_Smoke_Check();
    if (result == 0u) {
        return 1;
    }
#endif
#if defined(OPENJ7_TEST_BENCH)
    result = OLT_Bench_Smoke_Check();
    if (result == 0u) {
        return 1;
    }
#endif
#if defined(OPENJ7_TEST_EEPROM)
    {
        /* uCsim не моделирует внешнюю 24LC04; проверяем границу без I2C-транзакции. */
        if (EEPROM24_Read_Byte(EEPROM24_CAPACITY)
                != EEPROM24_INVALID_ARGUMENT) {
            return 1;
        }
    }
#endif
#if defined(OPENJ7_TEST_CUTOFF)
    Sensors_Init();
    Cutoff_Init();
    if (Cutoff_DSA_Smoke_Check() == 0u) {
        return 1;
    }
    g_sensor_throttle_raw = 1u;
    Sensors_Publish_RPM_Raw((uint16_t)
        Calibration_Scalar_J7_203_oboroty_blokirovki_vpryska[0]
        * OPENJ7_LIMIT_RPM_PER_COUNT + 1u);
    Cutoff_Update_Overrev();
    if (g_overrev_cut_active == 0u) {
        return 1;
    }
    Sensors_Publish_RPM_Raw((uint16_t)(g_sensor_rpm_raw - 1u));
    Cutoff_Update_Overrev();
    if (g_overrev_cut_active != 0u) {
        return 1;
    }
#endif
#if defined(OPENJ7_TEST_PHASE)
    {
        uint16_t compare_capture = 0u;
        uint16_t expected_compare;
        uint8_t compare_scheduled = 0u;
        uint16_t compare_probe = openj7_ccu_event_compare_value(
            0x1D48u, 100u, 0xD5u);
        phase_smoke_failure = 0u;
        if (compare_probe != 0x1DEEu) {
            phase_smoke_failure = 0x10u;
            return (int)compare_probe;
        }
        phase_smoke_iteration = 0u;
        phase_smoke_capture = 0x1000u;

        Sensors_Init();
        Fuel_Init();
        Gtc_Init();
        /* В тестовом IHX нет CTP-байтов, их добавляет генератор BIN/.j7. */
        Phase_Sync_Init(0u, 0u, 0u);
        Idle_Set_Mode_Active(1u);
        Sensors_Set_Idle_Active(1u, 0u);
        if (g_phase_sync_active != 0u) {
            phase_smoke_failure = 0x11u;
            return 1;
        }

        Sensors_Init();
        Phase_Sync_Init(0u, 1u, 0u);
        Idle_Set_Mode_Active(1u);
        Sensors_Set_Idle_Active(1u, 0u);
        if (g_phase_sync_active == 0u) {
            phase_smoke_failure = 0x12u;
            return 1;
        }
        Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        for (phase_smoke_iteration = 0u;
                phase_smoke_iteration < 3u; ++phase_smoke_iteration) {
            phase_smoke_capture = (uint16_t)(phase_smoke_capture + 100u);
            Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        }
        phase_smoke_capture = (uint16_t)(phase_smoke_capture + 300u);
        Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        for (phase_smoke_iteration = 0u;
                phase_smoke_iteration < 8u; ++phase_smoke_iteration) {
            phase_smoke_capture = (uint16_t)(phase_smoke_capture + 100u);
            Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        }
        phase_smoke_capture = (uint16_t)(phase_smoke_capture + 160u);
        Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        if (g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE
                || g_phase_sync_active != 0u) {
            phase_smoke_failure = 0x13u;
            return 1;
        }
        for (phase_smoke_iteration = 0u;
                phase_smoke_iteration < sizeof(phase_smoke_vectors);
                phase_smoke_iteration =
                    (uint8_t)(phase_smoke_iteration + 5u)) {
            phase_smoke_rpm = (uint16_t)(
                ((uint16_t)phase_smoke_vectors[phase_smoke_iteration] << 8)
                | phase_smoke_vectors[phase_smoke_iteration + 1u]);
            phase_smoke_ticks = (uint16_t)(
                ((uint16_t)phase_smoke_vectors[phase_smoke_iteration + 2u] << 8)
                | phase_smoke_vectors[phase_smoke_iteration + 3u]);
            phase_smoke_shift =
                phase_smoke_vectors[phase_smoke_iteration + 4u];
            if (phase_smoke_check() != 0u) {
                return 1;
            }
        }
        /* Проверяем пусковые карты и общий injector-stage отдельно. */
        Start_Init();
        Start_Set_Inputs(200u, 0u, 0u, 0u);
        g_start_throttle_raw = 0u;
        Start_Update_Starter_State(200u, 0u);
        if (Start_Is_Cranking() == 0u) {
            phase_smoke_failure = 0x14u;
            return 1;
        }
        Start_Notify_Crank_Event();
        Start_Calculate();
        if (g_start_fuel_request != 127u) {
            phase_smoke_failure = 0x17u;
            return 1;
        }
        g_fuel_test_request = g_start_fuel_request;
        g_fuel_test_paired_mode = 0u;
        g_fuel_test_rpm_q4 = 0u;
        g_fuel_test_gbc_q4 = 0xEFu;
        Fuel_Test_Calculate_Injector_Pulse();
        if (g_injector_final_value != 160u
                || g_injector_pulse_ticks != 213u) {
            phase_smoke_failure = 0x18u;
            return 1;
        }
        g_fuel_test_paired_mode = 1u;
        Fuel_Test_Calculate_Injector_Pulse();
        if (g_injector_final_value != 150u
                || g_injector_pulse_ticks != 200u) {
            phase_smoke_failure = 0x19u;
            return 1;
        }
        OPENJ7_PHASE_SMOKE_CASE(200u, 200u, 0u);
        OPENJ7_PHASE_SMOKE_CASE(200u, 834u, 1u);
        Start_Init();

        /* Штатный вектор 628 проверяет Compare в обоих режимах впрыска. */
        injector_inputs.rpm_q4 = 0x50u;
        injector_inputs.gbc_q4 = 0x80u;
        g_fuel_test_request = 628u;
        g_fuel_test_paired_mode = 0u;
        g_fuel_test_rpm_q4 = 0x50u;
        g_fuel_test_gbc_q4 = 0x80u;
        Fuel_Test_Calculate_Injector_Pulse();
        if (g_injector_final_value != 505u
                || g_injector_pulse_ticks != 673u) {
            phase_smoke_failure = 0x15u;
            return 1;
        }
        g_fuel_test_paired_mode = 1u;
        Fuel_Test_Calculate_Injector_Pulse();
        if (g_injector_final_value != 312u
                || g_injector_pulse_ticks != 416u) {
            phase_smoke_failure = 0x16u;
            return 1;
        }
        Sensors_Init();
        Start_Init();
        Knock_Init();
        HAL_Compare_Init();
        Ignition_Scheduler_Reset();
        g_ignition_paired_mode = 1u;
        Sensors_Publish_RPM_Raw(3000u);
        g_gtc_acceleration_ignition_retard = 0u;
        Ignition_Test_Build_Events(80u, 1u);
        phase_smoke_capture = 0x1000u;
        Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        for (phase_smoke_iteration = 0u;
                phase_smoke_iteration < 3u; ++phase_smoke_iteration) {
            phase_smoke_capture = (uint16_t)(phase_smoke_capture + 100u);
            Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        }
        phase_smoke_capture = (uint16_t)(phase_smoke_capture + 300u);
        Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
        for (phase_smoke_iteration = 0u;
                phase_smoke_iteration < 28u; ++phase_smoke_iteration) {
            HAL_Compare_Init();
            phase_smoke_capture = (uint16_t)(phase_smoke_capture + 100u);
            Sensors_Smoke_Trigger_Capture(phase_smoke_capture);
            if (HAL_Smoke_Compare_Enabled_Mask() == 0x60u) {
                compare_capture = phase_smoke_capture;
                compare_scheduled = 1u;
                break;
            }
        }
        expected_compare = (uint16_t)(compare_capture
            + (uint16_t)(((uint16_t)200u * 0xD5u) >> 8));
        if (compare_scheduled == 0u) {
            phase_smoke_failure = 0x31u;
            return 1;
        }
        if (HAL_Smoke_Compare_Enabled_Mask() != 0x60u) {
            phase_smoke_failure = 0x32u;
            return 1;
        }
        if (HAL_Smoke_Read_Compare(5u) != expected_compare) {
            phase_smoke_failure = 0x33u;
            return 1;
        }
        if (HAL_Smoke_Read_Compare(6u) != expected_compare) {
            phase_smoke_failure = 0x34u;
            return 1;
        }
        if ((HAL_Smoke_Coil_Pin_Mask() & 0x60u) != 0u) {
            phase_smoke_failure = 0x35u;
            return 1;
        }
        HAL_Smoke_Trigger_CCU_Compare(0x20u);
        if (HAL_Smoke_Read_Compare(5u) != (uint16_t)(
                expected_compare + g_ignition_active_dwell_ticks)
                || (HAL_Smoke_Coil_Pin_Mask() & 0x20u) == 0u) {
            phase_smoke_failure = 0x36u;
            return 1;
        }
    }
#endif
#if !defined(OPENJ7_TEST_PHASE)
#if defined(OPENJ7_TEST_PUMP)
    if (Pump_Smoke_Check() == 0u) {
        return 1;
    }
#endif
#if defined(OPENJ7_TEST_STACK_GUARD)
    if (g_da10_diagnostic_status[0] != 0xFFu
            || g_da10_diagnostic_status[1] != 0xFFu
            || g_da10_diagnostic_status[2] != 0xFFu
            || g_da10_diagnostic_status[3] != 0xFFu) {
        return 1;
    }
#if defined(__SDCC)
    if (int6_context_probe() != 0u) {
        return 1;
    }
#endif
#if defined(OPENJ7_TEST_DTC_MASK)
    {
        for (stack_guard_test_byte_index = 0u;
                stack_guard_test_byte_index < 8u;
                ++stack_guard_test_byte_index) {
            Diagnostics_Test_Set_DTC_Mask(stack_guard_test_byte_index, 0u);
            for (stack_guard_test_bit_index = 0u;
                    stack_guard_test_bit_index < 8u;
                    ++stack_guard_test_bit_index) {
                if (Diagnostics_Test_DTC_Mask_Enabled(
                        (uint8_t)(stack_guard_test_byte_index * 8u
                            + stack_guard_test_bit_index)) != 0u) {
                    return 1;
                }
            }
            Diagnostics_Test_Set_DTC_Mask(stack_guard_test_byte_index, 0xFFu);
            for (stack_guard_test_bit_index = 0u;
                    stack_guard_test_bit_index < 8u;
                    ++stack_guard_test_bit_index) {
                if (Diagnostics_Test_DTC_Mask_Enabled(
                        (uint8_t)(stack_guard_test_byte_index * 8u
                            + stack_guard_test_bit_index)) == 0u) {
                    return 1;
                }
            }
        }
        Diagnostics_Test_Set_DTC_Mask(0u, 0x7Du);
    }
#endif
    Diagnostics_Clear_All_DTCs();
    g_stack_overflow = 0u;
    stack_guard_init();
    if (Diagnostics_DTC_Code_For_EEPROM_Index(9u)
                != OPENJ7_DTC_RAM_ERROR
            || stack_guard_check() == 0u || g_stack_overflow != 0u
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_RAM_ERROR) != 0u) {
        return 1;
    }
    OPENJ7_STACK_CANARY_SECOND = 0x00u;
    if (stack_guard_check() != 0u || g_stack_overflow == 0u) {
        return 1;
    }
    Diagnostics_Process();
    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_RAM_ERROR) == 0u) {
        return 1;
    }
#if defined(OPENJ7_TEST_DTC_MASK)
    Diagnostics_Clear_All_DTCs();
    stack_guard_init();
    Diagnostics_Test_Set_DTC_Mask(0u, 0x3Du);
    OPENJ7_STACK_CANARY_SECOND = 0x00u;
    if (stack_guard_check() != 0u || g_stack_overflow == 0u) {
        return 1;
    }
    Diagnostics_Process();
    if (g_dtc_list[9u].status == OPENJ7_DTC_STATUS_ACTIVE
            || g_stack_overflow == 0u) {
        return 1;
    }
    Diagnostics_Test_Set_DTC_Mask(0u, 0x7Du);
    Diagnostics_Process();
    if (g_dtc_list[9u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    {
        Diagnostics_Clear_All_DTCs();
        g_diagnostic_actuator_flags = 0xFFu;
        Diagnostics_Test_Set_DTC_Mask(0u, 0x08u);
        Diagnostics_Test_Set_DTC_Mask(1u, 0x01u);
        Diagnostics_Test_Set_DTC_Mask(2u, 0x01u);
        Diagnostics_Test_Set_DTC_Mask(4u, 0x10u);
        Diagnostics_Test_Set_DTC_Mask(7u, 0x0Fu);
        Diagnostics_Process();
        for (stack_guard_test_dtc_slot = 10u;
                stack_guard_test_dtc_slot < 18u;
                ++stack_guard_test_dtc_slot) {
            if (g_dtc_list[stack_guard_test_dtc_slot].code
                        != Diagnostics_DTC_Code_For_EEPROM_Index(
                            stack_guard_test_dtc_slot)
                    || g_dtc_list[stack_guard_test_dtc_slot].status
                        != OPENJ7_DTC_STATUS_ACTIVE) {
                return 1;
            }
        }

        Diagnostics_Clear_All_DTCs();
        for (stack_guard_test_dtc_slot = 0u;
                stack_guard_test_dtc_slot < 8u;
                ++stack_guard_test_dtc_slot) {
            Diagnostics_Test_Set_DTC_Mask(stack_guard_test_dtc_slot, 0u);
        }
        Diagnostics_Process();
        for (stack_guard_test_dtc_slot = 10u;
                stack_guard_test_dtc_slot < 18u;
                ++stack_guard_test_dtc_slot) {
            if (g_dtc_list[stack_guard_test_dtc_slot].status
                    == OPENJ7_DTC_STATUS_ACTIVE) {
                return 1;
            }
        }
        g_diagnostic_actuator_flags = 0u;
    }
    {
        static const uint8_t injector_pair_shifts[4] = { 4u, 2u, 0u, 6u };
        static const uint8_t injector_statuses[3] = { 1u, 0u, 2u };
        static const uint8_t injector_slot_bases[3] = { 26u, 30u, 34u };

        for (stack_guard_test_category = 0u;
                stack_guard_test_category < 3u;
                ++stack_guard_test_category) {
            for (stack_guard_test_cylinder = 0u;
                    stack_guard_test_cylinder < 4u;
                    ++stack_guard_test_cylinder) {
                stack_guard_test_bit_position = (uint8_t)(40u
                    + stack_guard_test_category * 4u
                    + stack_guard_test_cylinder);
                stack_guard_test_slot = (uint8_t)(
                    injector_slot_bases[stack_guard_test_category]
                    + stack_guard_test_cylinder);

                for (stack_guard_test_mask_byte = 0u;
                        stack_guard_test_mask_byte < 8u;
                        ++stack_guard_test_mask_byte) {
                    Diagnostics_Test_Set_DTC_Mask(
                        stack_guard_test_mask_byte, 0u);
                }
                Diagnostics_Clear_All_DTCs();
                g_diagnostic_actuator_flags = 0u;
                g_da10_diagnostic_status[0] = (uint8_t)(
                    injector_statuses[stack_guard_test_category]
                    << injector_pair_shifts[stack_guard_test_cylinder]);
                Diagnostics_Test_Set_DTC_Mask(
                    (uint8_t)(stack_guard_test_bit_position >> 3),
                    (uint8_t)(1u << (stack_guard_test_bit_position & 7u)));
                Diagnostics_Process();
                if (g_dtc_list[stack_guard_test_slot].code
                            != Diagnostics_DTC_Code_For_EEPROM_Index(
                                stack_guard_test_slot)
                        || g_dtc_list[stack_guard_test_slot].status
                            != OPENJ7_DTC_STATUS_ACTIVE) {
                    return 1;
                }

                Diagnostics_Clear_All_DTCs();
                for (stack_guard_test_mask_byte = 0u;
                        stack_guard_test_mask_byte < 8u;
                        ++stack_guard_test_mask_byte) {
                    Diagnostics_Test_Set_DTC_Mask(
                        stack_guard_test_mask_byte, 0u);
                }
                Diagnostics_Process();
                if (g_dtc_list[stack_guard_test_slot].status
                        == OPENJ7_DTC_STATUS_ACTIVE) {
                    return 1;
                }
            }
        }
        g_da10_diagnostic_status[0] = 0xFFu;
    }
    {
        Diagnostics_Clear_All_DTCs();
        Knock_Test_Set_Noise_Diagnostic_Flags(0x03u);
        for (stack_guard_test_mask_byte = 0u;
                stack_guard_test_mask_byte < 8u;
                ++stack_guard_test_mask_byte) {
            Diagnostics_Test_Set_DTC_Mask(stack_guard_test_mask_byte, 0u);
        }
        Diagnostics_Process();
        if (g_dtc_list[38u].status == OPENJ7_DTC_STATUS_ACTIVE
                || g_dtc_list[39u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Diagnostics_Test_Set_DTC_Mask(1u, 0x80u);
        Diagnostics_Process();
        if (g_dtc_list[38u].code != OPENJ7_DTC_ENGINE_NOISE_LOW
                || g_dtc_list[38u].status != OPENJ7_DTC_STATUS_ACTIVE
                || g_dtc_list[39u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Diagnostics_Test_Set_DTC_Mask(2u, 0x80u);
        Diagnostics_Process();
        if (g_dtc_list[39u].code != OPENJ7_DTC_ENGINE_NOISE_HIGH
                || g_dtc_list[39u].status != OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Knock_Test_Set_Noise_Diagnostic_Flags(0u);
    }
    {
        Diagnostics_Clear_All_DTCs();
        Diagnostics_Test_Set_Lambda_Diagnostic_State(0x83u);
        for (stack_guard_test_mask_byte = 0u;
                stack_guard_test_mask_byte < 8u;
                ++stack_guard_test_mask_byte) {
            Diagnostics_Test_Set_DTC_Mask(stack_guard_test_mask_byte, 0u);
        }
        Diagnostics_Process();
        if (g_dtc_list[40u].status == OPENJ7_DTC_STATUS_ACTIVE
                || g_dtc_list[7u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Diagnostics_Test_Set_DTC_Mask(3u, 0x08u);
        Diagnostics_Process();
        if (g_dtc_list[40u].code != OPENJ7_DTC_OXYGEN_INACTIVE
                || g_dtc_list[40u].status != OPENJ7_DTC_STATUS_ACTIVE
                || g_dtc_list[7u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Diagnostics_Test_Set_Lambda_Diagnostic_State(0u);
    }
    {
        Diagnostics_Clear_All_DTCs();
        EEPROMStore_Test_Set_Error(1u);
        for (stack_guard_test_mask_byte = 0u;
                stack_guard_test_mask_byte < 8u;
                ++stack_guard_test_mask_byte) {
            Diagnostics_Test_Set_DTC_Mask(stack_guard_test_mask_byte, 0u);
        }
        Diagnostics_Process();
        if (g_dtc_list[41u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Diagnostics_Test_Set_DTC_Mask(0u, 0x04u);
        Diagnostics_Process();
        if (g_dtc_list[41u].code != OPENJ7_DTC_EEPROM_ERROR
                || g_dtc_list[41u].status != OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        EEPROMStore_Test_Set_Error(0u);
        Diagnostics_Process();
        if (g_dtc_list[41u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
    }
    {
        Diagnostics_Clear_All_DTCs();
        g_voltage_monitor_expired = 1u;
        for (stack_guard_test_mask_byte = 0u;
                stack_guard_test_mask_byte < 8u;
                ++stack_guard_test_mask_byte) {
            Diagnostics_Test_Set_DTC_Mask(
                stack_guard_test_mask_byte, 0u);
        }
        Diagnostics_Process();
        if (g_dtc_list[42u].status == OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        Diagnostics_Test_Set_DTC_Mask(4u, 0x02u);
        Diagnostics_Process();
        if (g_dtc_list[42u].code != OPENJ7_DTC_POWER_LOSS
                || g_dtc_list[42u].status != OPENJ7_DTC_STATUS_ACTIVE) {
            return 1;
        }
        g_voltage_monitor_expired = 0u;
        Diagnostics_Process();
    }
    {
        for (stack_guard_test_status = 0u;
                stack_guard_test_status < 4u;
                ++stack_guard_test_status) {
            g_da10_diagnostic_status[3] =
                (uint8_t)(stack_guard_test_status << 4);
            for (stack_guard_test_slot = 43u;
                    stack_guard_test_slot < 47u;
                    ++stack_guard_test_slot) {
                stack_guard_test_expected = stack_guard_test_slot == 43u
                    ? (uint8_t)(stack_guard_test_status != 3u)
                    : (uint8_t)(stack_guard_test_status
                        == (stack_guard_test_slot == 44u ? 1u
                            : (stack_guard_test_slot == 45u ? 0u : 2u)));

                Diagnostics_Clear_All_DTCs();
                for (stack_guard_test_mask_byte = 0u;
                        stack_guard_test_mask_byte < 8u;
                        ++stack_guard_test_mask_byte) {
                    Diagnostics_Test_Set_DTC_Mask(
                        stack_guard_test_mask_byte, 0u);
                }
                Diagnostics_Process();
                if (g_dtc_list[stack_guard_test_slot].status
                        == OPENJ7_DTC_STATUS_ACTIVE) {
                    return 1;
                }
                Diagnostics_Test_Set_DTC_Mask(6u,
                    (uint8_t)(1u << (stack_guard_test_slot - 39u)));
                Diagnostics_Process();
                if ((g_dtc_list[stack_guard_test_slot].status
                            == OPENJ7_DTC_STATUS_ACTIVE)
                        != stack_guard_test_expected
                        || (stack_guard_test_expected != 0u
                            && g_dtc_list[stack_guard_test_slot].code
                                != Diagnostics_DTC_Code_For_EEPROM_Index(
                                    stack_guard_test_slot))) {
                    return 1;
                }
            }
        }
        g_da10_diagnostic_status[3] = 0xFFu;
    }
    Diagnostics_Clear_All_DTCs();
    g_hal_timer1_overrun = 1u;
    Diagnostics_Test_Set_DTC_Mask(0u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[47u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    Diagnostics_Test_Set_DTC_Mask(0u, 0x02u);
    Diagnostics_Process();
    if (g_dtc_list[47u].code != OPENJ7_DTC_TIMER1_OVERRUN
            || g_dtc_list[47u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    g_hal_timer1_overrun = 0u;
    Diagnostics_Clear_All_DTCs();
    HAL_Test_Set_20ms_Pending(1u);
    HAL_Main_Cycle_Complete();
    /* Пока тик не принят, это обычный новый запрос, а не опоздание работы. */
    if (g_hal_main_cycle_overrun != 0u) {
        return 1;
    }
    (void)HAL_Take_20ms_Tick();
    HAL_Test_Set_20ms_Pending(1u);
    HAL_Main_Cycle_Complete();
    Diagnostics_Test_Set_DTC_Mask(4u, 0u);
    Diagnostics_Process();
    if (g_dtc_list[48u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    Diagnostics_Test_Set_DTC_Mask(4u, 1u);
    Diagnostics_Process();
    if (g_dtc_list[48u].code != OPENJ7_DTC_MAIN_CYCLE_OVERRUN
            || g_dtc_list[48u].status != OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    (void)HAL_Take_20ms_Tick();
    HAL_Main_Cycle_Complete();
    Diagnostics_Process();
    if (g_hal_main_cycle_overrun != 0u
            || g_dtc_list[48u].status == OPENJ7_DTC_STATUS_ACTIVE) {
        return 1;
    }
    /* Полный тест 0325 вынесен в dtc_knock_ucsim_test.c, чтобы весь
     * набор тестов по-прежнему исполнялся в отдельных 64-КиБ образах. */
    /* Проверки выдержки и маски 0501 — в dtc_vss_ucsim_test.c. */
#endif
#if defined(OPENJ7_XSTACK_CANARY_ADDRESS)
    Diagnostics_Clear_All_DTCs();
    g_stack_overflow = 0u;
    stack_guard_init();
    OPENJ7_XSTACK_CANARY_SECOND = 0x00u;
    if (stack_guard_check() != 0u || g_stack_overflow == 0u) {
        return 1;
    }
    Diagnostics_Process();
    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_RAM_ERROR) == 0u) {
        return 1;
    }
#endif
#endif
#endif
    return 0;
#else
    uint8_t production_throttle_axis_q4;
    uint8_t production_map_surface;
    uint8_t production_20ms_tick;
    uint16_t production_pressure_axis_value;

    stack_guard_init();
    HAL_Init();
    production_eeprom_save_delay = 0u;
    production_ignition_state = 0u;
    production_maf_fallback_fill = 0u;
    Diagnostics_Init();
    Sensors_Init();
    EEPROM24_Init();
    Fuel_Init();
    Lambda_Init();
    Gtc_Init();
    Knock_Init();
    (void)EEPROMStore_Load_All();
    Idle_Init();
    Start_Init();
    Cutoff_Init();
    Boost_Init();
#if defined(ROTARY_ENGINE)
    Phase_Sync_Init(0u, 0u, 0u);
#else
    Phase_Sync_Init(Sensors_CTP_Has_Phase_Input(),
        Sensors_CTP_Sync_Phase_By_Misfire_Enabled(),
        Sensors_CTP_Phased_Start_Enabled());
#endif
    HAL_Compare_Init();
    OLT_Init();
    Heater_Init();
    Fan_Init();
    Pump_Init();
    Purge_Init();
    HAL_Interrupts_Enable();

    while (1)
    {
#if defined(OPENJ7_XRAM_BOOTLOADER)
        if (XramBootloader_Is_Receiving() != 0u) {
            XramBootloader_Poll();
            HAL_Watchdog_Feed();
            continue;
        }
#endif
        Sensors_DPKV_Process_Timeout();
        if (stack_guard_check() == 0u) {
            Process_Diagnostics();
            (void)DTC_Save_To_EEPROM();
            HAL_Watchdog_Request_Reset();
        }
        g_sensor_throttle_raw = Sensor_Read_Throttle();
        if ((Sensors_Get_Options_5F02() & 0x01u) == 0u) {
            g_sensor_map_raw = 0u;
            g_sensor_map_valid = 0u;
        } else {
            g_sensor_map_raw = Sensor_Read_MAP();
        }
        g_sensor_coolant_raw = Sensor_Read_Coolant();
        production_coolant_code = Sensor_Get_Coolant_Temperature_Code();
        production_charge_temp_code =
            Sensor_Get_Charge_Model_Temperature_Code(
                production_coolant_code);
        g_sensor_air_temp_raw = Sensor_Read_Air_Temp();
        production_air_temp_code = Sensor_Get_Air_Temperature_Code();
        g_sensor_egt_code = Sensor_Read_Exhaust_Temp();
        g_sensor_afr = Sensor_Read_AFR(production_coolant_code);
        production_rpm_value = Sensor_Get_F94A_RPM();
        production_rpm_coordinate = Calibration_Rpm_Runtime(production_rpm_value);
        production_rpm_index32 = Calibration_Rpm_Q4_To_Runtime32(production_rpm_coordinate);
        production_throttle_for_map = g_sensor_throttle_raw > 100u
            ? 100u : g_sensor_throttle_raw;
        if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_THROTTLE_SENSOR) != 0u) {
            /* code_4720 подаёт в карту готовый GBC_RT, не сырой fill. */
            if (Calibration_Map16_Sample(
                    Map_J7_492_immitator_dpdz_pri_avarii,
                    production_rpm_coordinate, g_gtc_gbc_coordinate,
                    &production_map_surface) != 0u) {
                production_throttle_for_map = production_map_surface > 100u
                    ? 100u : production_map_surface;
            }
        }
        {
            uint16_t coolant_rounding;

            /* code_3989/2B15 используют разные смещения при делении TWAT на 5. */
            coolant_rounding = Diagnostics_Is_DTC_Active(
                OPENJ7_DTC_COOLANT_SENSOR) != 0u ? 410u : 615u;
            production_coolant_index = (uint8_t)(
                ((uint16_t)production_coolant_code * 205u
                    + coolant_rounding) >> 10);
        }
        if (production_coolant_index > 0x24u) {
            production_coolant_index = 0x24u;
        }
        Start_Set_Inputs(production_rpm_value,
            production_coolant_index,
            production_rpm_index32, production_coolant_code);
        g_start_throttle_raw = Map_Throttle_Quantizer_101[
            production_throttle_for_map];
        production_20ms_tick = HAL_Take_20ms_Tick();
        if (production_20ms_tick != 0u) {
            uint8_t voltage_raw = Sensor_Read_Voltage();
            uint8_t voltage_valid = g_sensor_voltage_valid;

            OLT_Notify_20ms_Tick();
            if (g_sensor_throttle_valid != 0u) {
                Diagnostics_Update_Throttle_Monitor(
                    g_sensor_throttle_adc_average, 1u);
            }
            if (voltage_valid != 0u) {
                Diagnostics_Update_Voltage_Monitor(voltage_raw,
                    production_coolant_index,
                    production_rpm_value != 0u);
            }
            Diagnostics_Update_Lambda_Monitor(g_sensor_afr,
                production_rpm_value != 0u, 1u);
            Cutoff_Notify_20ms_Tick();
            Idle_Notify_20ms_Tick(production_rpm_value != 0u);
            Sensors_Update_VSS_20ms();
            if (voltage_valid != 0u) {
                Idle_Update_AC_Controller(
                    Map_Throttle_Quantizer_101[
                        production_throttle_for_map],
                    production_coolant_code, voltage_raw,
                    Sensors_Get_VSS_Speed_Raw());
            }
            Gtc_Update_Acceleration_Ignition_Retard(
                production_rpm_index32,
                Sensors_Get_VSS_Speed_Index(), g_sensor_vss_valid);
            Gtc_Update_Film_Block_State(production_coolant_index);
            if (voltage_valid != 0u) {
                Sensor_Update_Heater_Voltage(production_rpm_value);
                Diagnostics_Update_System_Voltage_Level(
                    g_sensor_heater_voltage_code, production_20ms_tick);
                Diagnostics_Update_Actuator_Monitors(
                    g_sensor_heater_voltage_code,
                    (uint8_t)(production_rpm_value != 0u),
                    production_20ms_tick);
            }
            Diagnostics_Update_MAF_Crank_Monitor(
                (uint8_t)(production_rpm_value != 0u),
                production_20ms_tick);
            if (voltage_valid != 0u) {
                Sensors_Update_MAF_Shutdown_Delay(voltage_raw);
            }
            /* code_305D работает в RESET_0: один вызов на тик RAM_29.0. */
            (void)Gtc_Update_Surface(
                production_rpm_coordinate,
                production_coolant_code);
            Cutoff_DSA_20ms_Tick();
            g_idle_voltage_coordinate = g_sensor_heater_voltage_coordinate;
            Launch_Update(production_rpm_value,
                Sensors_Get_VSS_Speed_Raw(), production_20ms_tick);
            g_ignition_launch_retard =
                Sensors_CTP_Launch_Ignition_Retard_Enabled() != 0u
                    ? g_launch_ignition_retard : 0u;
            /* RESET_0 ждёт RAM_29.0 перед обработкой ПХХ; задержка FF3E
             * поэтому должна считать проходы 20-мс цикла, а не обороты
             * быстрого цикла опроса C.
             */
            Cutoff_Calculate();
        }
        Heater_Set_Inputs(Sensors_CTP_Has_Oxygen_Sensor(),
            0u,
            g_sensor_heater_voltage_code, production_coolant_code,
            (uint8_t)(g_sensor_egt_valid != 0u
                && Sensors_CTP_Has_EGT_Sensor() != 0u
                && g_sensor_lambda_standard_thresholds != 0u),
            g_sensor_egt_code, 1u,
            g_sensor_heater_voltage_coordinate);
        /* В исходнике эти счётчики обновляются раз за цикл 20 мс. */
        /* Heater_Process публикует запрос нагревателя на DA10/OUT13. */
        if (production_20ms_tick != 0u) {
            Heater_Process();
            Fan_Calculate(production_coolant_code);
            Pump_Calculate(production_rpm_value);
        }
        Start_Update_Starter_State(production_rpm_value,
            production_20ms_tick);
        HAL_DA10_Set_LowBank_Mask(0x40u, g_start_starter_active);
        HAL_Idle_Stepper_Set_Enabled(
            (uint8_t)(production_rpm_value != 0u
                || Start_Is_Cranking() != 0u));
        Diagnostics_Update_Cutoff_Lamp(production_rpm_value);
        if (production_20ms_tick != 0u) {
            Lambda_Notify_20ms_Tick(g_heater_output_request);
        }
        {
            uint8_t throttle_code = Map_Throttle_Quantizer_101[
                production_throttle_for_map];
            production_throttle_open = (uint8_t)(throttle_code >=
                (production_throttle_open != 0u
                    ? Map_J7_343_polozhenie_zakrytogo_drosselya_tablitsa[
                        production_rpm_index32]
                    : Map_J7_342_polozhenie_otkrytogo_drosselya_tablitsa[
                        production_rpm_index32]));
        }
        Idle_Set_Mode_Active(
            production_rpm_value >= 500u
                && production_throttle_open == 0u
                && Start_Is_Cranking() == 0u
                && g_fuel_cut_active == 0u);
        if (production_20ms_tick != 0u) {
            uint8_t start_state_snapshot;

            if (Gtc_Update_Idle_Exit(g_idle_mode_active,
                    production_coolant_index) != 0u) {
                g_decel_ff3e =
                    Map_J7_216_zaderzhka_otklyucheniya_toplivopodachi[
                        production_rpm_index32];
            }
            start_state_snapshot = (uint8_t)Start_Get_State();
            Gtc_Update_Poststart_State(
                start_state_snapshot == OPENJ7_START_RUN
                    || start_state_snapshot == OPENJ7_START_WARMUP,
                production_coolant_index);
        }
#if defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN)
        Idle_Set_AC_Active(HAL_Get_Pin(OPENJ7_AC_INPUT_PORT,
            OPENJ7_AC_INPUT_PIN));
#endif
        if (Sensors_Take_DPKV_Update() != 0u) {
            Sensors_Update_MAF_Fuel_Load();
            Diagnostics_Process();
            /* production_throttle_for_map заранее ограничен диапазоном 0..100. */
            production_throttle_axis_q4 = Map_Throttle_Quantizer_101[
                production_throttle_for_map];
            if (((g_sensor_map_valid == 0u
                        && (Sensors_Get_Options_5F02() & 0x01u) != 0u)
                    || Diagnostics_Is_DTC_Active(
                        OPENJ7_DTC_MAP_SENSOR) != 0u)
                    && Calibration_Map16_Sample(
                        Map_J7_353_imitator_davleniya_pri_otkaze_dad,
                        production_rpm_coordinate,
                        production_throttle_axis_q4,
                        &production_map_surface) != 0u) {
                /* Source fallback publishes P=100*surface_byte. */
                /* surface*100*3/5 тождественно surface*60; весь диапазон
                 * 0..15300 помещается в 16 бит без изменения округления. */
                production_pressure_base =
                    (uint16_t)production_map_surface * 100u;
                production_pressure_axis_value =
                    (uint16_t)production_map_surface * 60u;
                production_pressure_coordinate = openj7_pressure_axis_coordinate(
                    production_pressure_axis_value,
                    Calibration_Scalar_J7_347_minimum_dlya_kvantovaniya_davleniya[0],
                    Calibration_Scalar_J7_348_diapazon_kvantovaniya_davleniya[0]);
            } else {
                production_pressure_base = Sensor_Read_MAP_Pressure();
                production_pressure_coordinate = openj7_pressure_axis_coordinate(
                    production_pressure_base,
                    Calibration_Scalar_J7_347_minimum_dlya_kvantovaniya_davleniya[0],
                    Calibration_Scalar_J7_348_diapazon_kvantovaniya_davleniya[0]);
            }
            production_maf_fallback_valid = 0u;
            if ((Sensors_Get_Options_5F02() & 0x01u) == 0u
                    && Diagnostics_Is_DTC_Active(OPENJ7_DTC_MAF_SENSOR) != 0u
                    && Diagnostics_Is_DTC_Active(OPENJ7_DTC_THROTTLE_SENSOR) == 0u
                    && Calibration_Map16_Sample(
                        Map_J7_495_tsiklovoe_napolnenie_pri_avarii_dmrv,
                        production_rpm_coordinate,
                        production_throttle_axis_q4,
                        &production_map_surface) != 0u) {
                uint8_t twat_index = production_coolant_index
                    < Map_Fuel_Temperature_Coolant_39_COUNT
                    ? production_coolant_index
                    : (uint8_t)(Map_Fuel_Temperature_Coolant_39_COUNT - 1u);
                production_maf_fallback_fill = openj7_maf_fallback_fill(
                    production_map_surface,
                    Map_Fuel_Temperature_Coolant_39[twat_index],
                    Map_J7_496_korrektsiya_avariynogo_tsh_na_khkh[twat_index],
                    g_idle_mode_active);
                production_maf_fallback_valid = 1u;
            }
            fuel_inputs.options_5f02 = Sensors_Get_Options_5F02();
            fuel_inputs.runtime_speed_q4 =
                production_rpm_coordinate;
            fuel_inputs.rpm = Calibration_Rpm_Quantize_6(
                production_rpm_value);
            if (g_sensor_vss_valid != 0u) {
                (void)Diagnostics_Update_Rpm_Threshold_Lamp(
                    Sensors_Get_VSS_Speed_Index(), fuel_inputs.rpm);
            }
            fuel_inputs.psm_q4 = g_idle_psm > 0xF0u
                ? 0xF0u : g_idle_psm;
            fuel_inputs.rpm_runtime32 = production_rpm_index32;
            fuel_inputs.pressure_base_low =
                (uint8_t)production_pressure_base;
            fuel_inputs.pressure_base_high =
                (uint8_t)(production_pressure_base >> 8);
            fuel_inputs.pressure_base_is_scaled = 1u;
            fuel_inputs.throttle_raw =
                production_throttle_for_map;
            fuel_inputs.pressure_coordinate =
                production_pressure_coordinate;
            fuel_inputs.air_temp_current = production_air_temp_code;
            fuel_inputs.air_temp_target = production_charge_temp_code;
            fuel_inputs.air_temp_previous_filter =
                (uint8_t)g_fuel_temperature_state;
            fuel_inputs.air_temperature_index =
                production_air_temp_code > 38u
                    ? 38u : production_air_temp_code;
            fuel_inputs.air_temperature_valid =
                g_sensor_air_temp_valid;
            fuel_inputs.coolant_curve_index =
                production_coolant_index;
            fuel_inputs.coolant_curve_fraction = 0u;
            fuel_inputs.coolant_temperature_code =
                production_coolant_code;
            fuel_inputs.previous_fill_low =
                (uint8_t)g_fuel_filtered_fill;
            fuel_inputs.previous_fill_high =
                (uint8_t)(g_fuel_filtered_fill >> 8);
            fuel_inputs.temp_filter_q8 =
                Calibration_Scalar_J7_172_koeffitsient_filtra[0];
            fuel_inputs.normal_fill_filter_q8 =
                Calibration_Scalar_J7_166_koeffitsient_filtra[0];
            fuel_inputs.idle_fill_filter_q8 =
                Calibration_Scalar_J7_167_koeffitsient_filtra_dlya_khkh[0];
            fuel_inputs.idle_filter_selected = g_idle_mode_active;
            fuel_inputs.capture_mode = 0u;
            fuel_inputs.maf_fallback_fill_valid = production_maf_fallback_valid;
            fuel_inputs.maf_fallback_fill_low = (uint8_t)production_maf_fallback_fill;
            fuel_inputs.maf_fallback_fill_high = (uint8_t)(production_maf_fallback_fill >> 8);

            injector_inputs.request_before_static_scale = 0u;
            injector_inputs.rpm_q4 = production_rpm_coordinate;
            injector_inputs.gbc_q4 = g_gtc_gbc_coordinate;
            {
                uint8_t voltage_raw = Sensor_Read_Voltage();

                if (g_sensor_voltage_valid != 0u) {
                    injector_inputs.voltage_q4 =
                        (uint8_t)(voltage_raw & 0xE0u);
                }
            }
            injector_inputs.paired_mode = (uint8_t)(
                g_phase_state != OPENJ7_PHASE_SYNCED_CAM
                && g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE);
            injector_inputs.injector_disabled = 0u;

            Start_Calculate();
            Fuel_Set_Start_Request(g_start_fuel_request);
            g_fuel_warmup_factor_q7 =
                Start_Get_Warmup_Correction_Q7();
            g_fuel_warmup_correction_active =
                Start_Uses_Warmup_Correction();
            Ignition_Set_Start_Override(g_start_ignition_raw,
                Start_Is_Active());
            Knock_Set_Runtime_State(production_rpm_value,
                production_rpm_coordinate,
                production_rpm_index32,
                g_gtc_gbc_coordinate,
                (uint8_t)(Sensors_Get_Options_5F02() & 0x20u));
            Sensor_Read_Knock();
            Knock_Set_Sensor_Level(g_sensor_knock_raw,
                g_sensor_knock_valid);
            Knock_Process();

            Lambda_Set_Idle_Context(g_idle_mode_active,
                production_coolant_index);
            Lambda_Set_Learning_Enabled(g_sensor_afr_valid);
            Lambda_Set_Inputs(production_rpm_coordinate,
                production_throttle_axis_q4, production_pressure_coordinate,
                Sensors_CTP_Ignition_Pressure_Mode_Enabled(),
                g_sensor_afr,
                g_sensor_afr_valid,
                g_sensor_afr_valid);
            Lambda_Calculate();

            g_fuel_inputs_valid = 1u;
            g_injector_inputs_valid = 1u;
            Ignition_Set_Production_Inputs(production_rpm_coordinate,
                g_sensor_throttle_raw,
                production_pressure_coordinate,
                production_coolant_index);
            Ignition_Set_Dwell_Inputs(production_rpm_coordinate,
                g_sensor_heater_voltage_coordinate,
                Sensors_CTP_Coil_Paired_Mode_Enabled());
            Fuel_Calculate();
            Fuel_Update_Injection_Phase(production_rpm_value);
            /* Расчетная температура ОГ в ASM не зависит от наличия датчика ОГ. */
            Sensor_Update_Expected_Exhaust_Temp(
                Sensors_Get_MAF_Airflow_Or(g_fuel_derived_fill),
                g_fuel_cut_active);
            Ignition_Calculate();
            /* При невалидном VSS датчик уже сбросил индекс передачи в ноль. */
            Boost_Set_Inputs(production_rpm_coordinate,
                g_sensor_throttle_raw,
                g_sensor_map_raw, production_air_temp_code,
                Sensors_Get_VSS_Speed_Index());
            Boost_Calculate();
#if !defined(ROTARY_ENGINE)
            HAL_Schedule_Events();
#endif
            Idle_Calculate();
            Start_Apply_Idle_Position(g_idle_steps);
            if (Diagnostics_Is_DTC_Active(
                    OPENJ7_DTC_THROTTLE_SENSOR) != 0u
                    && Start_Is_Idle_Override() == 0u) {
                /* ASM code_4720 напрямую задаёт USSM таблицей отказа ДПДЗ. */
                g_idle_steps = Map_J7_498_polozhenie_rkhkh_pri_otkaze_dpdz[
                    production_coolant_index];
            }
        }
        Purge_Calculate(production_20ms_tick);
        {
            uint8_t hardware_flags = Sensors_Get_Hardware_6051();

            if ((hardware_flags & 0x02u) != 0u) {
                /* В J7ESA продувка имеет приоритет и использует P5.2/IN3. */
                HAL_DA10_Set_P52_PWM_Ticks(g_purge_duty, 1u);
            } else {
                HAL_Boost_PWM_Set(g_wgdc_duty,
                    (hardware_flags & 0x04u) != 0u ? 1u : 0u);
            }
        }
        HAL_Compare_Service();
        Process_Diagnostics();
        /* code_58EE публикует запрос CE через F9A7.4. */
        HAL_DA10_Set_LowBank_Mask(0x10u,
            (uint8_t)(Diagnostics_Any_DTC_Active() != 0u
                    || g_diagnostic_lamp_request != 0u
                    || Lambda_Startup_Lamp_Is_Active() != 0u
                    || g_diagnostic_cutoff_lamp_request != 0u));
        Sensors_Set_Idle_Active(g_idle_mode_active,
            g_cam_fault_active);
        production_observe_ignition_off();
        if (g_sensor_poweroff_pending != 0u) {
            EEPROMStore_Request_If_Dirty();
        }
        Idle_Service_Engine_Stop_Synchronization(production_coolant_index);
        Process_OLT();
#if defined(OPENJ7_XRAM_BOOTLOADER)
        /* После handoff первые байты XSEG заняты образом. */
        if (XramBootloader_Is_Receiving() != 0u) {
            HAL_Watchdog_Feed();
            continue;
        }
#endif
        HAL_Main_Cycle_Complete();
        if (production_20ms_tick != 0u) {
            if (production_eeprom_save_delay != 0u) {
                --production_eeprom_save_delay;
            } else if (g_dtc_eeprom_dirty != 0u) {
                production_eeprom_save_delay = 49u;
                (void)EEPROMStore_Begin_Commit();
            }
        }
        if (g_eeprom_store_error == 0u || production_20ms_tick != 0u) {
            (void)EEPROMStore_Service();
        }
        HAL_Watchdog_Feed();
    }
#endif
}
