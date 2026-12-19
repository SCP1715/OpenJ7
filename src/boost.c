#include "boost.h"

#include "calibration.h"
#include "diagnostics.h"
#include "knock.h"
#include "sensors.h"

#define BOOST_RPM_AXIS_MAX ((uint16_t)OPENJ7_RPM_SCALE_MAX)
#define BOOST_RPM_AXIS_FLOOR ((uint16_t)(OPENJ7_RPM_SCALE_MAX / 31UL))
#define BOOST_RPM_AXIS_BIAS ((uint16_t)(OPENJ7_RPM_SCALE_MAX % 31UL == 1UL))
#define BOOST_RPM_AXIS_DIVISOR ((uint16_t)(BOOST_RPM_AXIS_FLOOR \
    + (BOOST_RPM_AXIS_BIAS == 0u ? 1u : 0u)))
#define BOOST_TD_ERROR_MIN (-40)
#define BOOST_TD_ERROR_MAX 42
#define BOOST_Q7_ONE 0x80u

OPENJ7_XDATA volatile uint8_t g_wgdc_duty;
OPENJ7_XDATA uint8_t g_boost_target_raw;
#if defined(OPENJ7_DEBUG)
OPENJ7_XDATA volatile int16_t g_boost_error_raw;
#endif

static OPENJ7_XDATA uint16_t boost_rpm;
static OPENJ7_XDATA uint8_t boost_rpm_q4;
static OPENJ7_XDATA uint8_t boost_throttle_raw;
static OPENJ7_XDATA uint8_t boost_pressure_raw;
static OPENJ7_XDATA uint8_t boost_air_temp_raw;
static OPENJ7_XDATA uint8_t boost_gear_index;
static OPENJ7_XDATA int16_t boost_integral_error;
static OPENJ7_XDATA int16_t boost_previous_error;

/* Вызовы делят значения до 25627; формула точна для этого диапазона. */
static uint8_t boost_divide_by_255(uint16_t value)
{
    uint8_t high = (uint8_t)(value >> 8);

    /* value = 255*high + (high + low); все вызовы ограничены 25627. */
    if ((uint8_t)value >= (uint8_t)(0xFFu - high)) {
        ++high;
    }
    return high;
}

static uint8_t boost_rpm_index(uint16_t rpm)
{
    if (rpm >= BOOST_RPM_AXIS_MAX) {
        return 31u;
    }
    if (rpm == 0u) {
        return 0u;
    }
    /* Для 10200 используются (RPM-1)/329, для 7470 — RPM/241;
     * обе формы дают floor(RPM*31/MAX), кроме верхней точки. */
    return (uint8_t)((rpm - BOOST_RPM_AXIS_BIAS)
        / BOOST_RPM_AXIS_DIVISOR);
}

static uint8_t boost_apply_transition_zone(uint8_t duty)
{
    uint8_t lower;
    uint8_t upper;
    uint8_t coordinate;
    uint16_t interval;
    uint16_t product;

    if ((Sensors_Get_Options_5F02() & 0x01u) != 0u) {
        interval = Sensors_Get_DPKV_Interval();
        coordinate = Calibration_Rpm_Quantize_6(interval);
        lower = Calibration_Scalar_J7_231_perekhodnaya_zona_po_oborotam_nachalo[0];
        upper = Calibration_Scalar_J7_232_perekhodnaya_zona_po_oborotam_konets[0];
    } else {
        coordinate = boost_pressure_raw;
        lower = Calibration_Scalar_J7_233_perekhodnaya_zona_po_davleniyu_nachalo[0];
        upper = Calibration_Scalar_J7_234_perekhodnaya_zona_po_davleniyu_konets[0];
    }

    if (coordinate <= lower) {
        return 0u;
    }
    if (coordinate >= upper || upper <= lower) {
        return duty;
    }

    /* ASM линейно вводит запрос WGDC между нижней и верхней границами зоны. */
    product = (uint16_t)duty * (uint8_t)(coordinate - lower);
    return (uint8_t)(product / (uint8_t)(upper - lower));
}

static uint8_t boost_knock_level(void)
{
    uint8_t channel;
    uint8_t level = 31u;

    /* ASM выбирает минимум четырёх уровней и ограничивает индекс 31. */
    for (channel = 0u; channel < OPENJ7_KNOCK_CHANNEL_COUNT; ++channel) {
        uint8_t retard = Knock_Get_Retard(channel);

        if (retard < level) {
            level = retard;
        }
    }
    return level;
}

static int16_t clamp_signed(int16_t value, int16_t low, int16_t high)
{
    if (value < low) {
        return low;
    }
    if (value > high) {
        return high;
    }
    return value;
}

void Boost_Init(void)
{
#ifndef OPENJ7_COLD_START
    boost_rpm = 0u;
    boost_rpm_q4 = 0u;
    boost_throttle_raw = 0u;
    boost_pressure_raw = 0u;
    boost_air_temp_raw = 0u;
    boost_gear_index = 0u;
    boost_integral_error = 0;
    boost_previous_error = 0;
    g_wgdc_duty = 0u;
    g_boost_target_raw = 0u;
#endif
#if defined(OPENJ7_DEBUG)
    g_boost_error_raw = 0;
#endif
}

void Boost_Set_Inputs(uint16_t rpm, uint8_t rpm_q4,
    uint8_t throttle_raw, uint8_t pressure_raw, uint8_t air_temp_raw,
    uint8_t gear_index)
{
    boost_rpm = rpm;
    boost_rpm_q4 = rpm_q4;
    boost_throttle_raw = throttle_raw;
    boost_pressure_raw = pressure_raw;
    boost_air_temp_raw = air_temp_raw;
    boost_gear_index = gear_index < Map_J7_226_korrektsiya_wgdc_po_peredache_COUNT
        ? gear_index
        : (Map_J7_226_korrektsiya_wgdc_po_peredache_COUNT - 1u);
}

void Boost_Calculate(void)
{
    uint8_t throttle_q4;
    uint8_t target;
    uint8_t base_raw;
    uint8_t gear_factor;
    uint8_t air_factor = BOOST_Q7_ONE;
    uint8_t temp_fraction;
    uint8_t temp_index;
    uint8_t td_index;
    uint8_t rpm_index;
    uint8_t throttle_percent;
    uint8_t throttle_factor;
    uint8_t knock_correction;
    uint8_t knock_level;
    int16_t error;
    int16_t td_correction;
    int16_t td_min;
    int16_t td_max;
    int16_t derivative;
    int16_t integral_term;
    int16_t duty;

    g_wgdc_duty = 0u;
    g_boost_target_raw = 0u;
#if defined(OPENJ7_DEBUG)
    g_boost_error_raw = 0;
#endif
    if (g_dtc_list[OPENJ7_DTC_SLOT_MAP].status
                == OPENJ7_DTC_STATUS_ACTIVE
            || boost_pressure_raw
                <= Calibration_Scalar_J7_351_min_napryazhenie_atsp_dad_dlya_diagnostiki[0]
            || boost_pressure_raw
                > Calibration_Scalar_J7_352_maks_napryazhenie_atsp_dad_dlya_diagnostiki[0]) {
        boost_integral_error = 0;
        boost_previous_error = 0;
        return;
    }
    throttle_q4 = Map_Throttle_Quantizer_101[
        boost_divide_by_255((uint16_t)boost_throttle_raw * 100u)];
    if (Calibration_Map16_Sample(
                Map_J7_224_zhelaemoe_davlenie_nadduva,
                boost_rpm_q4, throttle_q4, &target) == 0u) {
        return;
    }

    g_boost_target_raw = target;
    /* Нулевая цель в базовой калибровке означает отсутствие запроса наддува. */
    if (target == 0u) {
        boost_integral_error = 0;
        boost_previous_error = 0;
        return;
    }

    rpm_index = boost_rpm_index(boost_rpm);
    base_raw = Map_J7_225_bazovyy_duty_wgdc[rpm_index];
    gear_factor = Map_J7_226_korrektsiya_wgdc_po_peredache[boost_gear_index];
    if (g_sensor_air_temp_valid != 0u) {
        duty = (int16_t)((uint16_t)boost_air_temp_raw * 38u);
        temp_index = boost_divide_by_255((uint16_t)duty);
        temp_fraction = (uint8_t)((uint16_t)duty
            - (uint16_t)temp_index * 255u);
        if (Calibration_Linear_Sample(
                Map_J7_227_korrektsiya_wgdc_po_tvozdukha,
                Map_J7_227_korrektsiya_wgdc_po_tvozdukha_COUNT,
                temp_index, temp_fraction, &air_factor) == 0u) {
            return;
        }
    }

    error = (int16_t)target - (int16_t)boost_pressure_raw;
#if defined(OPENJ7_DEBUG)
    g_boost_error_raw = error;
#endif
    error = clamp_signed(error, BOOST_TD_ERROR_MIN, BOOST_TD_ERROR_MAX);
    td_index = (uint8_t)(((uint16_t)(error - BOOST_TD_ERROR_MIN) * 31u)
        / (BOOST_TD_ERROR_MAX - BOOST_TD_ERROR_MIN));
    td_correction = Map_J7_228_korrektsiya_wgdc_po_boost_error_turbo_dynamics_td[
        td_index];
    td_min = Map_J7_229_ogranichenie_td_snizu_po_rpm[rpm_index];
    td_max = Map_J7_230_ogranichenie_td_sverkhu_po_rpm[rpm_index];
    if (td_min > td_max) {
        int16_t swap = td_min;
        td_min = td_max;
        td_max = swap;
    }
    boost_integral_error = (int16_t)(boost_integral_error + error);
    boost_integral_error = clamp_signed(boost_integral_error, -1024, 1024);
    derivative = (int16_t)(error - boost_previous_error);
    boost_previous_error = error;
    /* TODO: Stage 4 — provisional integer I/D scales pending the reference cadence. */
    integral_term = (int16_t)(boost_integral_error / 128);
    derivative = (int16_t)(derivative / 8);
    td_correction = clamp_signed(
        (int16_t)(td_correction + integral_term + derivative),
        td_min, td_max);

    /* Базовая таблица — byte full-scale; коэффициенты передачи/температуры Q7. */
    duty = boost_divide_by_255((uint16_t)base_raw * 100u + 127u);
    /* До обеих операций duty неотрицателен; промежуточные максимумы
     * 25500 и 50809 помещаются в uint16_t.
     */
    duty = (int16_t)(((uint16_t)duty * gear_factor + 0x40u) >> 7);
    duty = (int16_t)(((uint16_t)duty * air_factor + 0x40u) >> 7);
    duty = (int16_t)(duty + td_correction);
    if (duty < 0) {
        duty = 0;
    } else if (duty > 100) {
        duty = 100;
    }
    duty = boost_apply_transition_zone((uint8_t)duty);

    /* MOD00_FNE5B9: THR_CODE -> 0x8D75, затем минимум четырёх уровней
     * knock -> 0x7FDE; исходный порядок — умножение, затем вычитание. */
    throttle_percent = boost_divide_by_255(
        (uint16_t)boost_throttle_raw * 100u);
    throttle_factor = Map_J7_235_korrektsiya_wgdt_po_drosselyu[
        throttle_percent];
    duty = boost_divide_by_255(
        (uint16_t)duty * throttle_factor + 127u);
    knock_level = boost_knock_level();
    knock_correction = Map_J7_236_korrektsiya_wgdc_pri_detonatsii[
        knock_level];
    knock_correction = boost_divide_by_255(
        (uint16_t)knock_correction * 100u + 127u);
    if (duty < (int16_t)knock_correction) {
        duty = 0;
    } else {
        duty = (int16_t)(duty - knock_correction);
    }
    g_wgdc_duty = (uint8_t)duty;

    /* TODO: Stage 4 — подтвердить шкалы MAP→кПа и частоту/полярность PWM. */
}
