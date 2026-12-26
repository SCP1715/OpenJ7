#include "lambda.h"

#include "calibration.h"
#include "calibration_data.h"
#include "cutoff.h"
#include "diagnostics.h"
#include "eeprom_store.h"
#include "knock.h"
#include "sensors.h"
#include "start.h"

#define LAMBDA_MEASURED_MINIMUM 0x0Au
#define LAMBDA_MEASURED_MAXIMUM 0xEFu
#define LAMBDA_STEP_MAXIMUM 4u
#define LAMBDA_MINIMUM_ALF1 (0x80u - LAMBDA_CORRECTION_LIMIT)
#define LAMBDA_20MS_TICKS_PER_SECOND 50u

OPENJ7_XDATA uint8_t g_lambda_target_raw;
OPENJ7_XDATA uint8_t g_lambda_measured_raw;
OPENJ7_XDATA int8_t g_lambda_correction;
OPENJ7_XDATA int8_t g_lambda_learning_table[256];
OPENJ7_BIT g_lambda_learning_dirty;
OPENJ7_BIT g_lambda_nb_learning_state_ready;

static OPENJ7_XDATA uint8_t lambda_rpm_q4;
static OPENJ7_XDATA uint8_t lambda_throttle_q4;
static OPENJ7_XDATA uint8_t lambda_pressure_q4;
static OPENJ7_BIT lambda_use_pressure;
static OPENJ7_BIT lambda_enabled;
static OPENJ7_BIT lambda_sample_ready;
#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
OPENJ7_BIT g_lambda_learning_enabled;
#define lambda_learning_enabled g_lambda_learning_enabled
#else
static OPENJ7_BIT lambda_learning_enabled;
#endif
static OPENJ7_XDATA uint8_t lambda_learning_samples;
static OPENJ7_XDATA uint8_t lambda_current_cell;
static OPENJ7_BIT lambda_learning_inhibit;
static OPENJ7_XDATA uint8_t lambda_learning_inhibit_counter;
static OPENJ7_BIT lambda_idle_active;
static OPENJ7_XDATA uint8_t lambda_idle_temperature_index;
static OPENJ7_XDATA uint8_t lambda_last_direction;
static uint8_t lambda_transition_delay;
static OPENJ7_XDATA uint8_t lambda_cycle_delay;
static OPENJ7_XDATA uint8_t lambda_regulation_delay;
static OPENJ7_XDATA uint8_t lambda_extra_fuel_delay;
static OPENJ7_XDATA uint8_t lambda_after_cut_delay;
static OPENJ7_XDATA uint8_t lambda_centering_delay;
static OPENJ7_XDATA uint8_t lambda_learning_stable_cycles;
static OPENJ7_XDATA uint8_t lambda_last_stable_rpm;
static OPENJ7_XDATA uint8_t lambda_last_stable_load;
static OPENJ7_XDATA uint8_t lambda_f834;
static OPENJ7_XDATA uint8_t lambda_f835;
static OPENJ7_XDATA uint8_t lambda_uptime_seconds;
#if defined(__SDCC)
__data __at (0x4B) uint8_t lambda_uptime_20ms_ticks;
#else
static uint8_t lambda_uptime_20ms_ticks;
#endif
static OPENJ7_BIT lambda_resume_pending;
static OPENJ7_BIT lambda_decel_resume_pending;
static OPENJ7_XDATA uint8_t lambda_centered_once;
static OPENJ7_BIT lambda_stability_initialized;
static OPENJ7_BIT lambda_centering_pending;

static void lambda_limit_alf1(void);

static void lambda_update_alf_limit(void)
{
    uint8_t period =
        Calibration_Scalar_J7_219_skorost_izmeneniya_korrektsii_sostava_smesi[0];

    ++lambda_f834;
    if (lambda_f834 == period) {
        lambda_f834 = 0u;
        if (lambda_f835 != 0xFFu) {
            ++lambda_f835;
        }
    }
}

static void lambda_update_after_fuel_resume(void)
{
    uint8_t coolant_index = lambda_idle_temperature_index;
    uint8_t start_index =
        Calibration_Scalar_J7_098_nachalnaya_temperatura_progretogo_dvigatelya[0];
    uint8_t base;
    uint8_t decrease;
    uint8_t lower_bound;
    uint8_t candidate;
    uint16_t product;
    uint8_t period =
        Calibration_Scalar_J7_219_skorost_izmeneniya_korrektsii_sostava_smesi[0];

    if (start_index >= Map_J7_094_bazovyy_sostav_smesi_COUNT) {
        start_index = Map_J7_094_bazovyy_sostav_smesi_COUNT - 1u;
    }
    base = Map_J7_032_sostav_smesi_na_khkh[coolant_index];
    if (lambda_f835 > base) {
        lambda_f835 = base;
    }

    ++lambda_f834;
    if (lambda_f834 != period) {
        return;
    }
    lambda_f834 = 0u;

    base = Map_J7_094_bazovyy_sostav_smesi[start_index];
    decrease = base < 0x80u ? (uint8_t)(0x80u - base) : 0u;
    product = (uint16_t)Map_J7_095_korrektsiya_bazovogo_sostava_smesi[
        coolant_index] * decrease;
    base = (uint8_t)(Map_J7_094_bazovyy_sostav_smesi[coolant_index]
        + (uint8_t)(product >> 8));
    /* code_B027: нижняя граница вычисляется в 8-битной арифметике. */
    lower_bound = (uint8_t)(base
        - Calibration_Scalar_J7_218_korrektsiya_sostava_smesi_pri_vozobnovlenii_toplivopodachi[0]);
    candidate = (uint8_t)(lambda_f835 - 1u);
    if (candidate >= lower_bound) {
        lambda_f835 = candidate;
    }
}

void Lambda_Notify_20ms_Tick(uint8_t heater_active)
{
    /* В J7ESA TF1_0 делит переполнения Timer-1 счетчиком RAM_46=0x14
     * и выставляет RAM_29.0; основной цикл code_2CDE ждёт этот флаг.
     * На каждом таком проходе RESET_0 достигает code_4EEB и вызывает
     * code_AFFC, где увеличивается F834 и сравнивается с картой 219.
     * Поэтому один шаг F834 — именно тик 20 мс, а не событие ДПКВ.
     */

    /* code_B027 вызывается из RESET_0 при выходе из отсечки. Ставим
     * pending по состоянию ПХХ на том же 20-мс событии и обновляем F835
     * на первом проходе после снятия отсечки, а не на произвольном ДПКВ.
     */
    if (g_decel_cut_active != 0u) {
        lambda_decel_resume_pending = 1u;
    } else if (lambda_decel_resume_pending != 0u
            && g_fuel_cut_active == 0u) {
        lambda_decel_resume_pending = 0u;
        lambda_update_after_fuel_resume();
    }

    /* code_AFFC вызывается позже code_B027 в проходе RESET_0. */
    lambda_update_alf_limit();

    /* F807 в J7ESA — секундный счётчик от включения питания ЭБУ. */
    ++lambda_uptime_20ms_ticks;
    if (lambda_uptime_20ms_ticks >= LAMBDA_20MS_TICKS_PER_SECOND) {
        lambda_uptime_20ms_ticks = 0u;
        if (lambda_uptime_seconds != 0xFFu) {
            ++lambda_uptime_seconds;
        }
        Sensors_Lambda_Notify_Second_Tick(heater_active);
    }
}

OPENJ7_BIT Lambda_Startup_Lamp_Is_Active(void)
{
    return lambda_uptime_seconds
        < Calibration_Scalar_J7_487_vremya_do_gasheniya_lampy_ce_pri_vkl_zazhiganiya[0];
}

static void lambda_limit_alf1(void)
{
    uint8_t alf1 = (uint8_t)(0x80u + (uint8_t)g_lambda_correction);

    /* ALF_1 в C хранится как signed-дельта от нейтрального кода 0x80. */
    if (alf1 > lambda_f835) {
        g_lambda_correction = lambda_f835 < LAMBDA_MINIMUM_ALF1
            ? (int8_t)-LAMBDA_CORRECTION_LIMIT
            : (int8_t)(lambda_f835 - 0x80u);
    }
}

static uint8_t lambda_update_stability(uint8_t rpm_q4, uint8_t load_q4)
{
    uint8_t rpm = (uint8_t)(rpm_q4 >> 4);
    uint8_t load = (uint8_t)(load_q4 >> 4);
    uint8_t tolerance = Calibration_Scalar_J7_285_dopusk_na_statsionarnost_dlya_obucheniya[0];
    /* Обе координаты — тетрады 0..15, signed-разность помещается в байт. */
    uint8_t rpm_delta = (uint8_t)(rpm - lambda_last_stable_rpm);
    uint8_t load_delta = (uint8_t)(load - lambda_last_stable_load);

    if ((int8_t)rpm_delta < 0) {
        rpm_delta = (uint8_t)(0u - rpm_delta);
    }
    if ((int8_t)load_delta < 0) {
        load_delta = (uint8_t)(0u - load_delta);
    }

    if (lambda_stability_initialized == 0u) {
        lambda_stability_initialized = 1u;
        lambda_learning_stable_cycles = 0u;
    } else if (rpm_delta <= tolerance && load_delta <= tolerance) {
        if (lambda_learning_stable_cycles != 0xFFu) {
            ++lambda_learning_stable_cycles;
        }
    } else {
        lambda_learning_stable_cycles = 0u;
        lambda_centering_pending = 0u;
        lambda_centering_delay = 0u;
    }
    lambda_last_stable_rpm = rpm;
    lambda_last_stable_load = load;
    return rpm_delta > load_delta ? rpm_delta : load_delta;
}

#if Map_J7_103_pamyat_obucheniya_tolko_j7olt_COUNT != 256
#error Lambda learning requires exactly 256 cells
#endif

void Lambda_Reset_Learning(void)
{
    uint8_t cell = 0u;

    /* Ячейки содержат signed-байт; полный обход 256 элементов
     * завершается переполнением индекса, без 16-битного счётчика. */
    do {
        int8_t initial = (int8_t)Calibration_Read_U8(
            Map_J7_103_pamyat_obucheniya_tolko_j7olt, (uint8_t)cell);

        if (initial > LAMBDA_CORRECTION_LIMIT) {
            initial = LAMBDA_CORRECTION_LIMIT;
        } else if (initial < -LAMBDA_CORRECTION_LIMIT) {
            initial = -LAMBDA_CORRECTION_LIMIT;
        }
        g_lambda_learning_table[cell] = (int8_t)initial;
    } while (++cell != 0u);
    g_lambda_learning_dirty = 0u;
}

#if defined(OPENJ7_ENABLE_TEST_API)
uint8_t Lambda_Save_Learning(void)
{
    return EEPROMStore_Commit_If_Dirty();
}
#endif

void Lambda_Init(void)
{
    g_lambda_target_raw = 0u;
    g_lambda_measured_raw = 0xFFu;
#ifndef OPENJ7_COLD_START
    g_lambda_correction = 0;
    lambda_rpm_q4 = 0u;
    lambda_throttle_q4 = 0u;
    lambda_pressure_q4 = 0u;
    lambda_use_pressure = 0u;
    lambda_enabled = 0u;
    lambda_sample_ready = 0u;
    lambda_learning_enabled = 0u;
    g_lambda_nb_learning_state_ready = 0u;
    lambda_learning_samples = 0u;
    lambda_current_cell = 0u;
#endif
    Lambda_Reset_Learning_Inhibit();
#ifndef OPENJ7_COLD_START
    lambda_idle_active = 0u;
    lambda_idle_temperature_index = 0u;
    lambda_last_direction = 0u;
    lambda_transition_delay = 0u;
    lambda_cycle_delay = 0u;
    lambda_regulation_delay = 0u;
    lambda_extra_fuel_delay = 0u;
    lambda_after_cut_delay = 0u;
    lambda_centering_delay = 0u;
    lambda_learning_stable_cycles = 0u;
    lambda_last_stable_rpm = 0u;
    lambda_last_stable_load = 0u;
    lambda_f834 = 0u;
#endif
    lambda_f835 = 0xFFu;
#ifndef OPENJ7_COLD_START
    lambda_uptime_seconds = 0u;
    lambda_uptime_20ms_ticks = 0u;
    lambda_resume_pending = 0u;
    lambda_decel_resume_pending = 0u;
    lambda_centered_once = 0u;
    lambda_stability_initialized = 0u;
    lambda_centering_pending = 0u;
#endif
    Lambda_Reset_Learning();
}

void Lambda_Reset_Learning_Inhibit(void)
{
    lambda_learning_inhibit = 0u;
}

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
void Lambda_Set_Learning_Enabled(uint8_t enabled)
{
    lambda_learning_enabled = enabled != 0u ? 1u : 0u;
}
#endif

void Lambda_Set_Idle_Context(uint8_t idle_active, uint8_t coolant_index)
{
    lambda_idle_active = idle_active != 0u ? 1u : 0u;
    lambda_idle_temperature_index = coolant_index <
        Map_J7_032_sostav_smesi_na_khkh_COUNT ? coolant_index :
        (Map_J7_032_sostav_smesi_na_khkh_COUNT - 1u);
}

void Lambda_Set_Inputs(uint8_t rpm_q4, uint8_t throttle_q4,
    uint8_t pressure_q4, uint8_t use_pressure, uint8_t measured_raw,
    uint8_t enabled, uint8_t sample_ready)
{
    lambda_rpm_q4 = rpm_q4;
    lambda_throttle_q4 = throttle_q4;
    lambda_pressure_q4 = pressure_q4;
    lambda_use_pressure = use_pressure != 0u ? 1u : 0u;
    g_lambda_measured_raw = measured_raw;
    lambda_enabled = enabled != 0u ? 1u : 0u;
    lambda_sample_ready = sample_ready != 0u ? 1u : 0u;
}

void Lambda_Reset_Correction(void)
{
    g_lambda_correction = 0;
    lambda_last_direction = 0u;
    lambda_transition_delay = 0u;
}

void Lambda_Calculate(void)
{
    uint8_t load_q4;
    uint8_t target;
    uint8_t coolant_index;
    uint8_t start_temperature_index;
    uint8_t initial_base;
    uint8_t current_base;
    uint8_t correction_coefficient;
    uint8_t knock_index;
    uint8_t knock_enrichment;
    uint8_t temperature_limit;
    uint8_t channel;
    uint8_t maximum_retard;
    uint8_t runtime_zone;
    uint8_t direction;
    uint8_t step_limit;
    uint8_t learning_step;
    uint8_t coolant_temperature;
    uint8_t warmup_seconds;
    uint8_t coordinate_gradient;
    uint16_t gradient_step;
    uint16_t correction_product;
    uint8_t step;
    int16_t correction;

    if (lambda_learning_enabled == 0u
            || g_sensor_lambda_standard_thresholds == 0u
            || g_sensor_rpm_raw == 0u) {
        g_lambda_nb_learning_state_ready = 0u;
    }
    if (lambda_learning_inhibit != 0u
            && Calibration_Rpm_Quantize_6(g_sensor_rpm_raw)
                <= Calibration_Scalar_J7_273_oboroty_otklyucheniya_kontrolya_detonatsii[0]) {
        /* ASM keeps F889 until it wraps; RPM_1 is the 6-RPM coordinate. */
        ++lambda_learning_inhibit_counter;
        if (lambda_learning_inhibit_counter == 0u) {
            lambda_learning_inhibit = 0u;
        }
    }

    /* Эти задержки считает вызов автомата, как WBL_LEARN в ASM; их единица
     * — вызов, а не физическое время. Частоту естественного caller нужно
     * определять отдельно, она не подтверждена исходной спецификацией. */
    if (lambda_transition_delay != 0u) {
        --lambda_transition_delay;
    }
    if (lambda_extra_fuel_delay != 0u) {
        --lambda_extra_fuel_delay;
    }
    if (lambda_after_cut_delay != 0u && g_fuel_cut_active == 0u) {
        --lambda_after_cut_delay;
    }
    if (lambda_regulation_delay != 0u) {
        --lambda_regulation_delay;
    }
    if (lambda_cycle_delay != 0u) {
        --lambda_cycle_delay;
    }

    /* F834/F835 обновляются на 20-мс событии; ниже остаётся только
     * переключение состояния отсечки и запуск послепусковой задержки.
     */
    if (g_fuel_cut_active != 0u) {
        lambda_resume_pending = 1u;
        if (g_decel_cut_active != 0u) {
            lambda_decel_resume_pending = 1u;
        }
    } else if (lambda_resume_pending != 0u) {
        lambda_resume_pending = 0u;
        lambda_after_cut_delay =
            Calibration_Scalar_J7_292_zaderzhka_posle_otsechki[0];
    }

    if (lambda_enabled == 0u
            || g_lambda_measured_raw < LAMBDA_MEASURED_MINIMUM
            || g_lambda_measured_raw > LAMBDA_MEASURED_MAXIMUM) {
        lambda_sample_ready = 0u;
        goto open_loop;
    }
    if (lambda_sample_ready == 0u) {
        return;
    }
    lambda_sample_ready = 0u;

    coolant_temperature = Sensor_Get_Coolant_Temperature_Code();
    if (coolant_temperature
            < Calibration_Scalar_J7_277_temperatura_vklyucheniya_regulirovaniya[0]
            || coolant_temperature
                >= Calibration_Scalar_J7_278_porog_temperatury_dlya_otklyucheniya_regulirovaniya[0]) {
        goto open_loop;
    }

    /* code_4D9B выбирает 379/380 по TWAT<381 и ждёт F807 секунд. */
    warmup_seconds = coolant_temperature
            < Calibration_Scalar_J7_381_temperatura_izmeneniya_vremeni_progreva[0]
        ? Calibration_Scalar_J7_379_vremya_progreva_pri_nizkoy_temperature[0]
        : Calibration_Scalar_J7_380_vremya_progreva_pri_vysokoy_temperature[0];
    if (lambda_uptime_seconds < warmup_seconds) {
        goto open_loop;
    }

    /* Пауза регулирования сохраняет поправку; выход из контура выше
     * сбрасывает её к нейтрали через open_loop. */
    if (lambda_after_cut_delay != 0u
            || lambda_extra_fuel_delay != 0u
            || lambda_regulation_delay != 0u
            || lambda_cycle_delay != 0u) {
        return;
    }

    if (g_fuel_cut_active != 0u || Start_Is_Active() != 0u) {
        return;
    }

    if (lambda_use_pressure != 0u) {
        load_q4 = lambda_pressure_q4;
        if (!Calibration_Map16_Sample(Map_Target_AFR_Pressure_16x16,
                lambda_rpm_q4, load_q4, &target)) {
            goto open_loop;
        }
    } else {
        load_q4 = lambda_throttle_q4;
        if (!Calibration_Map16_Sample(Map_Target_AFR_Throttle_16x16,
                lambda_rpm_q4, load_q4, &target)) {
            goto open_loop;
        }
    }
    /* code_E984 подставляет CODE[0x5FFF] в ALF_1 при отказе ДМРВ/ДПДЗ;
     * далее это значение проходит штатные температурные коррекции смеси. */
    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_MAF_SENSOR) != 0u
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_THROTTLE_SENSOR) != 0u) {
        target = Calibration_Scalar_J7_491_sostav_smesi_v_avariynom_rezhime[0];
    }
    runtime_zone = (uint8_t)((lambda_rpm_q4 & 0xF0u)
        | ((load_q4 & 0xF0u) >> 4));
    if ((Sensors_Get_Options_5F01() & 0x20u) != 0u) {
        lambda_current_cell = (uint8_t)((lambda_throttle_q4 & 0xF0u)
            | (lambda_pressure_q4 >> 4));
        coordinate_gradient = lambda_update_stability(
            lambda_pressure_q4, lambda_throttle_q4);
    } else {
        lambda_current_cell = (uint8_t)((lambda_throttle_q4 & 0xF0u)
            | (lambda_rpm_q4 >> 4));
        coordinate_gradient = lambda_update_stability(
            lambda_rpm_q4, lambda_throttle_q4);
    }
    if ((Map_J7_276_zona_regulirovaniya[runtime_zone] & 0x04u) == 0u) {
        lambda_last_direction = 0u;
        lambda_transition_delay = 0u;
        return;
    }
    if (lambda_idle_active != 0u) {
        /* TODO Stage 4: verify this table's raw-byte target scale on the bench. */
        target = Calibration_Read_U8(
            Map_J7_032_sostav_smesi_na_khkh,
            lambda_idle_temperature_index);
    }

    coolant_index = lambda_idle_temperature_index;
    start_temperature_index =
        Calibration_Scalar_J7_098_nachalnaya_temperatura_progretogo_dvigatelya[0];
    if (start_temperature_index >= Map_J7_094_bazovyy_sostav_smesi_COUNT) {
        start_temperature_index = Map_J7_094_bazovyy_sostav_smesi_COUNT - 1u;
    }

    /* ASM code_4E22..4E52: base mixture plus temperature-weighted
     * enrichment from the configured warmed-engine start point. */
    initial_base =
        Map_J7_094_bazovyy_sostav_smesi[start_temperature_index];
    current_base = Map_J7_094_bazovyy_sostav_smesi[coolant_index];
    correction_coefficient =
        Map_J7_095_korrektsiya_bazovogo_sostava_smesi[coolant_index];
    correction_product = target > initial_base
        ? (uint16_t)(target - initial_base) * correction_coefficient
        : 0u;
    correction_product >>= 8;
    target = (uint16_t)current_base + correction_product > 0xFFu
        ? 0xFFu : (uint8_t)(current_base + correction_product);

    /* ASM code_4E64..4EBF subtracts the calibrated enrichment at the
     * maximum per-cylinder knock level, then clamps AFR by coolant. */
    maximum_retard = 0u;
    for (channel = 0u; channel < OPENJ7_KNOCK_CHANNEL_COUNT; ++channel) {
        if (g_knock_retard[channel] > maximum_retard) {
            maximum_retard = g_knock_retard[channel];
        }
    }
    knock_index = maximum_retard >= Map_J7_096_obogaschenie_pri_detonatsii_COUNT
        ? Map_J7_096_obogaschenie_pri_detonatsii_COUNT - 1u
        : maximum_retard;
    knock_enrichment =
        Map_J7_096_obogaschenie_pri_detonatsii[knock_index];
    target = target > knock_enrichment
        ? (uint8_t)(target - knock_enrichment) : 0u;
    if ((uint8_t)(g_sensor_egt_expected_q8 >> 8)
            >= Calibration_Scalar_J7_441_temperatura_og_dlya_zaschity_neytralizatora[0]) {
        target = target
                > Calibration_Scalar_J7_442_korrektsiya_sostava_smesi_dlya_zaschity_neytralizatora[0]
            ? (uint8_t)(target
                - Calibration_Scalar_J7_442_korrektsiya_sostava_smesi_dlya_zaschity_neytralizatora[0])
            : 0u;
    }
    temperature_limit =
        Map_J7_097_ogranichenie_sostava_smesi_po_temperature[coolant_index];
    if (target > temperature_limit) {
        target = temperature_limit;
    }

    /* TODO: Stage 4 — Software Bench сверка температурной оси и единиц ALF. */
    g_lambda_target_raw = target;

    if (Sensors_CTP_Wideband_Lambda_Enabled() == 0u) {
        /* Значение 255 не должно оборачиваться в нулевой шаг. Сатурация
         * сохраняет смысл: результат всё равно ограничивается step_limit. */
        step = Calibration_Scalar_J7_296_porog_nechuvstvitelnosti[0];
        if (step != 0xFFu) {
            ++step;
        }
        direction = g_sensor_narrowband_lean != 0u ? 1u : 2u;
    } else {
        uint8_t measured = g_lambda_measured_raw;
        direction = measured > target ? 1u : 2u;
        step = direction == 1u ? (uint8_t)(measured - target)
            : (uint8_t)(target - measured);
        if (step <= Calibration_Scalar_J7_296_porog_nechuvstvitelnosti[0]) {
            lambda_last_direction = 0u;
            lambda_transition_delay = 0u;
            lambda_cycle_delay = lambda_idle_active != 0u
                ? Calibration_Scalar_J7_294_tsiklovaya_zaderzhka_na_khkh[0]
                : Calibration_Scalar_J7_293_tsiklovaya_zaderzhka[0];
            return;
        }
    }

    if (direction != lambda_last_direction) {
        lambda_last_direction = direction;
        lambda_transition_delay = direction == 1u
            ? Map_J7_288_zaderzhka_regulirovaniya_lean_rich[runtime_zone]
            : Map_J7_289_zaderzhka_regulirovaniya_rich_lean[runtime_zone];
    }
    if (lambda_transition_delay != 0u) {
        return;
    }

    step_limit = Map_J7_281_shag_izmeneniya_kr_pri_perekhode[runtime_zone];
    if (direction == 1u) {
        if (step_limit > Calibration_Scalar_J7_102_maks_skorost_obogascheniya_smesi[0]) {
            step_limit = Calibration_Scalar_J7_102_maks_skorost_obogascheniya_smesi[0];
        }
    } else if (step_limit > Calibration_Scalar_J7_101_maks_skorost_obedneniya_smesi[0]) {
        step_limit = Calibration_Scalar_J7_101_maks_skorost_obedneniya_smesi[0];
    }
    if (step_limit > LAMBDA_STEP_MAXIMUM) {
        step_limit = LAMBDA_STEP_MAXIMUM;
    }
    if (step > step_limit) {
        step = step_limit;
    }
    if (step == 0u) {
        return;
    }

    correction = (int16_t)g_lambda_correction;
    correction += direction == 1u ? (int16_t)step : -(int16_t)step;
    if (correction > LAMBDA_CORRECTION_LIMIT) {
        correction = LAMBDA_CORRECTION_LIMIT;
    } else if (correction < -LAMBDA_CORRECTION_LIMIT) {
        correction = -LAMBDA_CORRECTION_LIMIT;
    }
    g_lambda_correction = (int8_t)correction;
    lambda_limit_alf1();

    if (direction == 1u) {
        lambda_extra_fuel_delay =
            Calibration_Scalar_J7_291_zaderzhka_po_dopolnitelnomu_toplivu[0];
    }
    lambda_regulation_delay =
        Calibration_Scalar_J7_287_tsiklovaya_zaderzhka_pri_regulirovanii[0];

    if (lambda_learning_enabled != 0u
            && g_sensor_lambda_standard_thresholds != 0u
            && coolant_temperature
                > Calibration_Scalar_J7_280_temperatura_razresheniya_obucheniya[0]
            && lambda_learning_inhibit == 0u) {
        /* Аналог RAM_2B.4: защёлка появляется при входе в NB learning. */
        g_lambda_nb_learning_state_ready = 1u;
        if (lambda_learning_stable_cycles
                < Calibration_Scalar_J7_279_chislo_stabilnykh_tsiklov_dlya_obucheniya[0]) {
            lambda_learning_samples = 0u;
            lambda_centering_pending = 0u;
            lambda_centering_delay = 0u;
            return;
        }
        ++lambda_learning_samples;
        if (lambda_learning_samples
                >= Calibration_Scalar_J7_295_chislo_oprosov_shdk[0]) {
            int16_t learned = (int16_t)
                g_lambda_learning_table[lambda_current_cell];

            lambda_learning_samples = 0u;
            if (lambda_centering_pending == 0u) {
                lambda_centering_delay = lambda_centered_once == 0u
                    ? Calibration_Scalar_J7_283_zaderzhka_pri_pervom_tsentrirovanii[0]
                    : Calibration_Scalar_J7_284_zaderzhka_pri_posleduyuschem_tsentrirovanii[0];
                lambda_centering_pending = 1u;
            }
            if (lambda_centering_delay != 0u) {
                --lambda_centering_delay;
                return;
            }
            lambda_centering_pending = 0u;
            learning_step = Map_J7_282_shag_izmeneniya_kr_pri_tsentrirovanii[
                coolant_index];
            gradient_step = (uint16_t)coordinate_gradient
                * Calibration_Scalar_J7_286_gradient_tablitsy_obucheniya[0];
            if (gradient_step > 0xFFu - learning_step) {
                learning_step = 0xFFu;
            } else {
                learning_step = (uint8_t)(learning_step + gradient_step);
            }
            learned += direction == 1u
                ? (int16_t)learning_step : -(int16_t)learning_step;
            if (learned > LAMBDA_CORRECTION_LIMIT) {
                learned = LAMBDA_CORRECTION_LIMIT;
            } else if (learned < -LAMBDA_CORRECTION_LIMIT) {
                learned = -LAMBDA_CORRECTION_LIMIT;
            }
            g_lambda_learning_table[lambda_current_cell] = (int8_t)learned;
            g_lambda_learning_dirty = 1u;
            lambda_centered_once = 1u;
            if ((Sensors_Get_Options_5F01() & 0x10u) == 0u) {
                lambda_learning_inhibit = 1u;
                lambda_learning_inhibit_counter = 0u;
            }
        }
    }
    return;

open_loop:
    /* Ноль — нейтральная дельта от ALF=0x80. */
    Lambda_Reset_Correction();
}

#if defined(OPENJ7_TEST_BENCH)
int8_t Lambda_Get_Correction(void)
{
    return g_lambda_correction;
}
#endif

static int8_t lambda_effective_correction(void)
{
    if (lambda_enabled == 0u || g_sensor_afr_valid == 0u) {
        return 0;
    }
    int16_t correction = (int16_t)g_lambda_correction
        + (int16_t)g_lambda_learning_table[lambda_current_cell];

    if (correction > LAMBDA_CORRECTION_LIMIT) {
        return LAMBDA_CORRECTION_LIMIT;
    }
    if (correction < -LAMBDA_CORRECTION_LIMIT) {
        return -LAMBDA_CORRECTION_LIMIT;
    }
    return correction;
}

uint8_t Lambda_Get_Async_Injection_Factor(void)
{
    int8_t correction = (int8_t)lambda_effective_correction();
    uint8_t magnitude;
    uint8_t delta;

    /* За ±44% выход прежней формулы уже ограничен диапазоном 0x0F–0xF0. */
    if (correction <= -45) {
        return 0x0Fu;
    }
    if (correction >= 44) {
        return 0xF0u;
    }
    magnitude = (uint8_t)(correction < 0 ? -correction : correction);
    delta = (uint8_t)(((uint16_t)magnitude * 41u) >> 4);
    return correction < 0 ? (uint8_t)(0x80u - delta)
        : (uint8_t)(0x80u + delta);
}

uint8_t Lambda_Apply_Fuel_Correction(uint8_t base_value)
{
    uint16_t result = Lambda_Apply_Fuel_Correction_U16(base_value);

    return result > 0xFFu ? 0xFFu : (uint8_t)result;
}

uint16_t Lambda_Apply_Fuel_Correction_U16(uint16_t base_value)
{
    int8_t correction;

    if (Start_Is_Active() != 0u) {
        return base_value;
    }

    lambda_limit_alf1();
    correction = lambda_effective_correction();
    return Calibration_MulDiv_U16(base_value, (uint16_t)(100 + correction), 100u);
}
