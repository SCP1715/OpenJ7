#include "start.h"

#include "calibration.h"
#include "calibration_data.h"
#include "fuel.h"
#include "hal.h"
#include "idle.h"
#include "sensors.h"

#define START_TICKS_PER_SECOND 50u
#define STARTER_RPM_DWELL_MAX_PERIODS 100u

OPENJ7_BIT volatile g_start_starter_active;
OPENJ7_XDATA volatile uint8_t g_start_fuel_request;
OPENJ7_XDATA volatile uint8_t g_start_idle_position;
OPENJ7_XDATA volatile int8_t g_start_ignition_raw;
OPENJ7_XDATA volatile uint8_t g_state_2a3;

static OPENJ7_XDATA volatile uint16_t start_rpm;
static volatile uint8_t start_coolant_index;
static OPENJ7_XDATA volatile uint8_t start_rpm_index;
static OPENJ7_XDATA volatile uint8_t start_coolant_curve_index;
static OPENJ7_XDATA volatile uint8_t start_coolant_curve_fraction;
OPENJ7_XDATA volatile uint8_t g_start_throttle_raw;
static OPENJ7_XDATA volatile uint8_t start_counter;
static OPENJ7_XDATA volatile uint8_t start_crank_event_counter;
static OPENJ7_XDATA uint8_t start_repeat_fuel_pending;
static OPENJ7_XDATA volatile uint8_t start_idle_ramp_counter;
static OPENJ7_XDATA volatile uint16_t start_crank_elapsed_ticks;
static OPENJ7_XDATA volatile uint16_t start_sync_elapsed_ticks;
OPENJ7_XDATA volatile uint16_t g_start_starter_on_ticks;
static OPENJ7_XDATA volatile uint16_t start_starter_cooldown_ticks;
OPENJ7_XDATA volatile uint8_t g_start_rpm_dwell_ticks;
OPENJ7_XDATA uint8_t g_start_run_elapsed_seconds;
static OPENJ7_XDATA uint8_t start_run_elapsed_subticks;
static OPENJ7_XDATA volatile uint8_t start_f890_remaining;
static OPENJ7_XDATA volatile uint8_t start_f890_tick_20ms;
static OPENJ7_BIT volatile start_rpm_condition_below;
static OPENJ7_BIT volatile start_rpm_condition_valid;
static OPENJ7_BIT volatile start_starter_cooldown_active;
OPENJ7_BIT volatile g_start_drt_warmup_expired;
static OPENJ7_BIT volatile start_f890_initialized;
OpenJ7_Start_State start_state;
static OPENJ7_BIT volatile start_cranking_active;
static OPENJ7_XDATA volatile uint8_t start_poststart_remaining;
static OPENJ7_XDATA volatile uint8_t start_poststart_last_phase;

static uint8_t clamp_index(uint8_t index, uint8_t count)
{
    return index < count ? index : (uint8_t)(count - 1u);
}

static uint8_t apply_q7(uint8_t value, uint8_t factor)
{
    uint16_t product = (uint16_t)value * factor;
    product = (uint16_t)((product + 0x40u) >> 7);
    return product > 0xFFu ? 0xFFu : (uint8_t)product;
}

static uint8_t apply_start_q8(uint8_t value, uint8_t factor)
{
    return (uint8_t)(((uint16_t)value * factor) >> 8);
}

static void start_reset_timers(void)
{
    start_crank_elapsed_ticks = 0u;
    start_sync_elapsed_ticks = 0u;
    g_start_starter_on_ticks = 0u;
    start_starter_cooldown_ticks = 0u;
    g_start_rpm_dwell_ticks = 0u;
    g_start_run_elapsed_seconds = 0u;
    start_run_elapsed_subticks = 0u;
    start_f890_remaining = 0u;
    start_f890_tick_20ms = 0u;
    start_idle_ramp_counter = 0u;
    start_rpm_condition_below = 0u;
    start_rpm_condition_valid = 0u;
    start_starter_cooldown_active = 0u;
    g_start_drt_warmup_expired = 0u;
    start_f890_initialized = 0u;
}

static uint16_t start_get_duration_ticks(uint8_t seconds)
{
    return (uint16_t)seconds * START_TICKS_PER_SECOND;
}

static void start_enter_cranking(void)
{
    uint16_t initial_fill =
        Calibration_Scalar_J7_018_tsilindrovoe_gbc_na_puske[0];
    uint8_t was_running = start_state == OPENJ7_START_RUN
        || start_state == OPENJ7_START_WARMUP
        || start_state == OPENJ7_START_NORMAL;

    start_repeat_fuel_pending = was_running;
    /* ASM code_43A4 задаёт F82C:F82D калибровкой стартового GBC. */
    Fuel_Publish_Combined_Fill(initial_fill);
    g_fuel_filtered_fill = initial_fill;
    start_state = OPENJ7_START_CRANKING;
    start_cranking_active = 1u;
    start_crank_elapsed_ticks = 0u;
    start_sync_elapsed_ticks = 0u;
    g_start_starter_on_ticks = 0u;
    g_start_run_elapsed_seconds = 0u;
    start_run_elapsed_subticks = 0u;
    start_counter = 0u;
    start_crank_event_counter = 0u;
    g_start_starter_active = 1u;
    g_state_2a3 = 1u;
}

static void start_enter_run(void)
{
    start_repeat_fuel_pending = 0u;
    start_state = OPENJ7_START_RUN;
    start_cranking_active = 0u;
    g_start_run_elapsed_seconds = 0u;
    start_run_elapsed_subticks = 0u;
    start_idle_ramp_counter = 0u;
    start_poststart_remaining = 4u;
    start_poststart_last_phase = (uint8_t)(g_phase_index & 0x03u);
}

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
uint8_t Start_Crank_DPKV_Qualified(void)
{
    return g_start_starter_on_ticks >= START_TICKS_PER_SECOND ? 1u : 0u;
}
#endif

void Start_Init(void)
{
#ifndef OPENJ7_COLD_START
    g_start_starter_active = 0u;
    g_start_fuel_request = 0u;
    g_start_idle_position = 0u;
    g_start_ignition_raw = 0;
#endif
    g_state_2a3 = 1u;
#ifndef OPENJ7_COLD_START
    start_rpm = 0u;
    start_coolant_index = 0u;
    start_rpm_index = 0u;
    g_start_throttle_raw = 0u;
    start_counter = 0u;
    start_crank_event_counter = 0u;
    start_repeat_fuel_pending = 0u;
    start_poststart_remaining = 0u;
    start_poststart_last_phase = 0u;
#endif
    start_state = OPENJ7_START_OFF;
    start_cranking_active = 0u;
    start_reset_timers();
}

void Start_Set_Inputs(uint16_t rpm,
    uint8_t coolant_index, uint8_t rpm_index, uint8_t coolant_code)
{
    uint8_t curve_index = (uint8_t)(coolant_code / 5u);

    start_rpm = rpm;
    start_coolant_index = clamp_index(coolant_index,
        Map_J7_023_oboroty_polnogo_vykhoda_iz_rezhima_puska_COUNT);
    start_rpm_index = clamp_index(rpm_index,
        Map_J7_011_korrektsiya_po_rpm_COUNT);
    if (curve_index > 0x24u) {
        curve_index = 0x24u;
    }
    start_coolant_curve_index = curve_index;
    start_coolant_curve_fraction =
        (uint8_t)((coolant_code % 5u) * 0x33u);
    if (start_f890_initialized == 0u) {
        /* code_43FE loads CODE[0x8FBF] to F890 once after reset. */
        start_f890_remaining =
            Map_J7_029_vremya_deystviya_popravki_alf_obogaschenie_pri_puske[
                start_coolant_index];
        g_start_drt_warmup_expired = start_f890_remaining == 0u ? 1u : 0u;
        start_f890_initialized = 1u;
    }
}

void Start_Notify_Crank_Event(void)
{
    uint8_t period;

    if (start_cranking_active == 0u) {
        return;
    }
    if (start_crank_event_counter != 0xFFu) {
        ++start_crank_event_counter;
    }
    period = Calibration_Scalar_J7_015_puskovoy_period[0];
    if (period == 0u || start_counter >= period) {
        start_counter = 0u;
    }
    ++start_counter;
}

void Start_Update_Starter_State(uint16_t rpm, uint8_t tick_20ms)
{
    uint8_t exit_rpm_code;
    uint8_t starter_release_rpm_code;
    uint8_t rpm_is_below_threshold;
    uint8_t rpm_condition_changed;
    uint8_t starter_limit_seconds;
    uint8_t rpm_delay_periods;
    uint8_t starter_was_active;
    uint8_t cooldown_was_active;
    uint16_t starter_limit_ticks;
    uint16_t sync_delay_ticks;
    uint16_t sync_rpm;

    start_rpm = rpm;

    /* RAM2A.3 остаётся установленным до порога полного выхода из пуска. */
    if (g_state_2a3 != 0u
            && rpm >= (uint16_t)Map_J7_023_oboroty_polnogo_vykhoda_iz_rezhima_puska[
                start_coolant_index] * 10u) {
        g_state_2a3 = 0u;
    }

    /* code_3E22 raises RAM_29.1 on each 50th 20-ms pass; code_4F05
     * decrements F890 only on that pulse, then code_4F04 latches RAM_2A.7. */
    if (tick_20ms != 0u && start_f890_initialized != 0u
            && g_start_drt_warmup_expired == 0u) {
        ++start_f890_tick_20ms;
        if (start_f890_tick_20ms == START_TICKS_PER_SECOND) {
            start_f890_tick_20ms = 0u;
            --start_f890_remaining;
            if (start_f890_remaining == 0u) {
                g_start_drt_warmup_expired = 1u;
            }
        }
    }

    /* code_4536/code_549A use 0x605A as the RPM gate; after it is crossed,
     * F873 waits the calibrated 0x606F synchronization delay. */
    sync_rpm = (uint16_t)
        Calibration_Scalar_J7_022_oboroty_nachala_vykhoda_iz_rezhima_puska[0]
        * 10u;
    sync_delay_ticks = start_get_duration_ticks(
        Calibration_Scalar_J7_021_vremya_zaderzhki_sinkhronizatsii[0]);
    if (start_state == OPENJ7_START_CRANKING) {
        if (rpm >= sync_rpm) {
            if (tick_20ms != 0u) {
                ++start_sync_elapsed_ticks;
            }
            if (start_sync_elapsed_ticks >= sync_delay_ticks) {
                start_enter_run();
            }
        } else {
            start_sync_elapsed_ticks = 0u;
        }
    }

    starter_release_rpm_code =
        Map_J7_447_oboroty_otklyucheniya_startera[start_coolant_index];
    rpm_is_below_threshold =
        rpm < (uint16_t)starter_release_rpm_code * 10u ? 1u : 0u;
    starter_limit_seconds =
        Map_J7_446_maksimalnoe_vremya_raboty_startera[start_coolant_index];
    rpm_delay_periods = Calibration_Read_U8(
        Map_J7_448_vremya_raboty_startera_posle_poroga_otkl,
        start_coolant_index);
    starter_limit_ticks = start_get_duration_ticks(starter_limit_seconds);
    /* F95C растёт раз за 20-мс проход; raw clamp ограничивает выдержку 2 с. */
    if (rpm_delay_periods > STARTER_RPM_DWELL_MAX_PERIODS) {
        rpm_delay_periods = STARTER_RPM_DWELL_MAX_PERIODS;
    }

    starter_was_active = g_start_starter_active;
    cooldown_was_active = start_starter_cooldown_active;

    /* Счётчики относятся к состоянию, действовавшему между двумя вызовами. */
    if (tick_20ms != 0u) {
        if (start_state == OPENJ7_START_CRANKING) {
            ++start_crank_elapsed_ticks;
        }
        if (starter_was_active != 0u) {
            ++g_start_starter_on_ticks;
        }
        if (cooldown_was_active != 0u) {
            ++start_starter_cooldown_ticks;
        }
    }

    rpm_condition_changed = 0u;
    if (start_rpm_condition_valid == 0u) {
        start_rpm_condition_below = rpm_is_below_threshold;
        start_rpm_condition_valid = 1u;
        g_start_rpm_dwell_ticks = 0u;
        rpm_condition_changed = 1u;
    } else if (start_rpm_condition_below != rpm_is_below_threshold) {
        start_rpm_condition_below = rpm_is_below_threshold;
        g_start_rpm_dwell_ticks = 0u;
        rpm_condition_changed = 1u;
    } else if (tick_20ms != 0u
            && g_start_rpm_dwell_ticks < STARTER_RPM_DWELL_MAX_PERIODS) {
        ++g_start_rpm_dwell_ticks;
    }

    if (cooldown_was_active != 0u
            && start_starter_cooldown_ticks >= starter_limit_ticks) {
        start_starter_cooldown_active = 0u;
        start_starter_cooldown_ticks = 0u;
    }

    /* Ограничение 446 имеет приоритет и запускает паузу охлаждения той же длины. */
    if (starter_was_active != 0u
            && g_start_starter_on_ticks >= starter_limit_ticks) {
        g_start_starter_active = 0u;
        g_start_starter_on_ticks = 0u;
        start_starter_cooldown_active = 1u;
        start_starter_cooldown_ticks = 0u;
    } else if (start_rpm_condition_valid != 0u
            && (g_start_rpm_dwell_ticks >= rpm_delay_periods
                || (rpm_condition_changed != 0u
                    && start_state == OPENJ7_START_OFF))) {
        if (start_rpm_condition_below != 0u) {
            if (g_start_starter_active == 0u
                    && start_starter_cooldown_active == 0u) {
                start_enter_cranking();
            }
        } else {
            g_start_starter_active = 0u;
            if (start_state == OPENJ7_START_OFF) {
                start_enter_run();
            }
        }
    }

    if (start_state == OPENJ7_START_RUN
            || start_state == OPENJ7_START_WARMUP
            || start_state == OPENJ7_START_NORMAL) {
        if (tick_20ms != 0u && g_start_run_elapsed_seconds != 0xFFu) {
            ++start_run_elapsed_subticks;
            if (start_run_elapsed_subticks >= START_TICKS_PER_SECOND) {
                start_run_elapsed_subticks = 0u;
                ++g_start_run_elapsed_seconds;
            }
        }
    }
    if (start_state == OPENJ7_START_RUN) {
        /* code_4F04 sets RAM_2A.7 when the reset-started F890 expires. */
        if (g_start_drt_warmup_expired != 0u) {
            start_state = OPENJ7_START_WARMUP;
            start_idle_ramp_counter = 0u;
        }
    } else if (start_state == OPENJ7_START_WARMUP) {
        exit_rpm_code = Map_J7_023_oboroty_polnogo_vykhoda_iz_rezhima_puska[
            start_coolant_index];
        /* TODO: Stage 4 — подтвердить единицы этой границы оборотов. */
        if (rpm >= (uint16_t)exit_rpm_code * 10u) {
            start_state = OPENJ7_START_NORMAL;
        }
    }
}

static uint8_t start_sample_fuel(Calibration_Map_Ptr curve)
{
    uint8_t value;
    return Calibration_Linear_Sample(curve,
        Map_J7_010_bolshaya_tsiklovaya_podacha_COUNT,
        start_coolant_curve_index, start_coolant_curve_fraction, &value)
        ? value : 0u;
}

void Start_Calculate(void)
{
    uint8_t use_large_fuel;
    uint8_t base_fuel;
    uint8_t async_fuel;
    uint8_t correction;
    uint8_t throttle_index;
    uint8_t time_index;
    uint16_t combined;

    g_start_fuel_request = 0u;
    g_start_idle_position = 0u;
    g_start_ignition_raw = 0;

    if (start_state == OPENJ7_START_OFF
            || start_state == OPENJ7_START_NORMAL) {
        return;
    }

    g_start_idle_position =
        Map_J7_017_polozhenie_rkhkh_pri_puske[start_coolant_index];
    if (start_state != OPENJ7_START_CRANKING) {
        if (start_state == OPENJ7_START_RUN) {
            g_start_ignition_raw = Map_J7_019_uoz_na_puske[start_rpm_index];
        }
        return;
    }

    use_large_fuel = start_counter != 0u
        && (uint8_t)(start_counter - 1u)
            < Calibration_Scalar_J7_016_chislo_taktov_s_bolshey_podachey[0]
        ? 1u : 0u;
    base_fuel = use_large_fuel != 0u
        ? start_sample_fuel(Map_J7_010_bolshaya_tsiklovaya_podacha)
        : start_sample_fuel(Map_J7_009_malaya_tsiklovaya_podacha);
    if (use_large_fuel == 0u) {
        correction = Map_J7_011_korrektsiya_po_rpm[
            clamp_index(start_rpm_index,
                Map_J7_011_korrektsiya_po_rpm_COUNT)];
        base_fuel = apply_start_q8(base_fuel, correction);
    }

    throttle_index = (uint8_t)(((g_start_throttle_raw + 8u) & 0xF0u) >> 4);
    correction = Map_J7_012_korrektsiya_po_drosselyu[throttle_index];
    base_fuel = apply_start_q8(base_fuel, correction);

    if (use_large_fuel == 0u) {
        /* J7ESA code_1E05 multiplies the small-feed route by ID 13.
         * The separate large-feed route at code_1F56 does not read this map. */
        correction = Calibration_Read_Curve(
            Map_J7_013_korrektsiya_po_temperature_ozh,
            start_coolant_index);
        base_fuel = apply_start_q8(base_fuel, correction);
    }

    time_index = start_crank_event_counter;
    time_index = clamp_index(time_index,
        Map_J7_014_korrektsiya_po_vremeni_prokrutki_COUNT);
    correction = Map_J7_014_korrektsiya_po_vremeni_prokrutki[time_index];
    base_fuel = apply_start_q8(base_fuel, correction);

    async_fuel = 0u;
    if (start_repeat_fuel_pending != 0u) {
        async_fuel = Map_J7_007_asinkhronnaya_tsiklovaya_podacha[
            start_coolant_index];
        if ((Sensors_Get_Options_6052() & 0x04u) == 0u) {
            async_fuel = apply_q7(async_fuel,
                Map_J7_008_korrektsiya_gtca_po_tozh[start_coolant_index]);
        }
        start_repeat_fuel_pending = 0u;
    }
    /* ASM: установленный CODE[0x6052].2 пропускает поправку 008 по ТОЖ. */
    combined = (uint16_t)base_fuel + (uint16_t)(async_fuel >> 3);
    g_start_fuel_request = combined > 0xFFu ? 0xFFu : (uint8_t)combined;
    g_start_ignition_raw = Map_J7_019_uoz_na_puske[start_rpm_index];
}

uint8_t Start_Get_Poststart_Fuel_Addition(uint8_t gbc_coordinate)
{
    uint8_t phase;
    uint8_t index;

    if (start_poststart_remaining == 0u
            || start_state == OPENJ7_START_OFF
            || start_state == OPENJ7_START_CRANKING
            || start_state == OPENJ7_START_NORMAL) {
        return 0u;
    }
    phase = (uint8_t)(g_phase_index & 0x03u);
    if (phase == start_poststart_last_phase) {
        return 0u;
    }

    start_poststart_last_phase = phase;
    --start_poststart_remaining;
    /* GBC_RT_32 = ((GBC_RT + 4) >> 3), затем индекс карты 0x7CD7. */
    index = (uint8_t)((gbc_coordinate + 4u) >> 3);
    if (index >= Map_J7_221_dobavka_topliva_na_pervykh_4_taktakh_COUNT) {
        index = Map_J7_221_dobavka_topliva_na_pervykh_4_taktakh_COUNT - 1u;
    }
    return Map_J7_221_dobavka_topliva_na_pervykh_4_taktakh[index];
}

OPENJ7_BIT Start_Is_Active(void)
{
    return start_state == OPENJ7_START_CRANKING
        || start_state == OPENJ7_START_RUN ? 1u : 0u;
}

OPENJ7_BIT Start_Is_Cranking(void)
{
    return start_cranking_active;
}

OPENJ7_BIT Start_Is_Idle_Override(void)
{
    return start_state >= OPENJ7_START_CRANKING
        && start_state <= OPENJ7_START_WARMUP;
}

OPENJ7_BIT Start_Uses_Warmup_Correction(void)
{
    return ((uint8_t)start_state & 0xFEu) == OPENJ7_START_RUN;
}

uint8_t Start_Get_Warmup_Correction_Q7(void)
{
    uint8_t factor = 0x80u;

    if (start_state == OPENJ7_START_RUN) {
        factor = Map_J7_008_korrektsiya_gtca_po_tozh[
            start_coolant_index];
    } else if (start_state == OPENJ7_START_WARMUP) {
        factor = Map_J7_008_korrektsiya_gtca_po_tozh[
            start_coolant_index];
    }
    if (start_state == OPENJ7_START_RUN) {
        uint16_t enriched = (uint16_t)factor
            + Calibration_Scalar_J7_028_popravka_alf_obogaschenie_pri_puske[0];

        factor = enriched > 0xFFu ? 0xFFu : (uint8_t)enriched;
    }
    return factor;
}

uint8_t Start_Get_Coolant_Fallback_Index(void)
{
    uint8_t runtime_seconds = g_start_run_elapsed_seconds;

    /* CODE[0x7EF7] использует старший полубайт секундного счётчика F8AC.
     * TODO: Stage 4 — сопоставить start-run timer с полным uptime F8AC. */
    return runtime_seconds >= 240u
        ? 15u
        : (uint8_t)(runtime_seconds >> 4);
}

void Start_Apply_Idle_Position(uint8_t normal_steps)
{
    uint8_t bucket;
    uint8_t period;

    if (start_state == OPENJ7_START_CRANKING
            || start_state == OPENJ7_START_RUN) {
        g_idle_steps = g_start_idle_position;
        return;
    }
    if (start_state != OPENJ7_START_WARMUP) {
        return;
    }

    bucket = (uint8_t)(start_coolant_index / 7u);
    bucket = clamp_index(bucket,
        Map_J7_053_period_umensheniya_ustavki_rkhkh_COUNT);
    period = Map_J7_053_period_umensheniya_ustavki_rkhkh[bucket];
    if (period == 0u) {
        period = 1u;
    }
    ++start_idle_ramp_counter;
    if (start_idle_ramp_counter >= period) {
        start_idle_ramp_counter = 0u;
        if (g_start_idle_position > normal_steps) {
            --g_start_idle_position;
        } else if (g_start_idle_position < normal_steps) {
            ++g_start_idle_position;
        }
    }
    g_idle_steps = g_start_idle_position;
}

