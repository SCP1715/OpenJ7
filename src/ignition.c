#include "ignition.h"

#include "calibration.h"
#include "calibration_data.h"
#include "cutoff.h"
#include "diagnostics.h"
#include "fuel.h"
#include "gtc.h"
#include "hal.h"
#include "idle.h"
#include "knock.h"
#include "sensors.h"
#include "start.h"

OPENJ7_XDATA volatile uint16_t g_ignition_advance_ticks;
OPENJ7_XDATA volatile uint16_t g_ignition_dwell_ticks;
OPENJ7_XDATA volatile uint16_t g_ignition_deadline;
OPENJ7_XDATA volatile uint8_t g_ignition_raw_map_value;
OPENJ7_XDATA volatile uint8_t g_ignition_dwell_raw_value;
OPENJ7_XDATA volatile uint16_t g_ignition_input_rpm_raw;
#if !defined(ROTARY_ENGINE)
OPENJ7_BIT volatile g_ignition_paired_mode;

static void clear_ignition_compare_deadlines(void)
{
    g_ignition_compare_deadlines[0] = 0u;
    g_ignition_compare_deadlines[1] = 0u;
    g_ignition_compare_deadlines[2] = 0u;
    g_ignition_compare_deadlines[3] = 0u;
}

static void update_ignition_compare_deadlines(void)
{
    uint8_t slot;
    uint8_t cylinder;
    uint8_t paired;
    uint16_t deadline = 0u;
    uint16_t firing_cylinders;

    if (g_ignition_advance_ticks != 0u) {
        deadline = (uint16_t)(HAL_Timer2_Get()
            + g_ignition_advance_ticks);
    }
    clear_ignition_compare_deadlines();
    slot = (uint8_t)(g_phase_index & 0x03u);

    paired = (uint8_t)(g_ignition_paired_mode != 0u
        || (g_phase_state != OPENJ7_PHASE_SYNCED_CAM
            && g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE));
    firing_cylinders = Sensors_Map_Firing_Order_Slots(slot, paired);
    cylinder = (uint8_t)firing_cylinders;
    g_ignition_compare_deadlines[cylinder] = deadline;
    cylinder = (uint8_t)(firing_cylinders >> 8);
    if (cylinder < 4u) {
        g_ignition_compare_deadlines[cylinder] = deadline;
    }
}
#endif

static OPENJ7_BIT ignition_inputs_valid;
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
static OPENJ7_XDATA uint8_t ignition_use_pressure;
static OPENJ7_XDATA uint8_t ignition_mode;
#endif
static OPENJ7_XDATA uint8_t ignition_rpm_q4;
static OPENJ7_XDATA uint8_t ignition_throttle_raw;
static OPENJ7_XDATA uint8_t ignition_pressure_q4;
static OPENJ7_XDATA uint8_t ignition_direct_bit_5a;
static OPENJ7_XDATA uint8_t ignition_state_6b;
static OPENJ7_XDATA uint8_t ignition_correction_f802;
static OPENJ7_XDATA uint8_t ignition_coolant_index;
static OPENJ7_XDATA uint8_t ignition_air_index;
static OPENJ7_BIT ignition_air_correction_enabled;
static OPENJ7_BIT ignition_temperature_inputs_valid;
static OPENJ7_BIT ignition_dwell_inputs_valid;
static OPENJ7_XDATA uint8_t ignition_dwell_rpm_q4;
static OPENJ7_XDATA uint8_t ignition_dwell_voltage_q4;
static OPENJ7_BIT ignition_start_override_active;
static OPENJ7_XDATA int8_t ignition_start_override_raw;
OPENJ7_XDATA uint8_t g_ignition_launch_retard;
static OPENJ7_XDATA uint8_t ignition_advance_rate_ticks;
static OPENJ7_XDATA int8_t ignition_advance_rate_value;

OPENJ7_XDATA volatile uint8_t g_ignition_correction_f802;

#if defined(ROTARY_ENGINE)
#define ROTARY_HALF_TEETH (TRIGGER_TOTAL_TEETH / 2u)
#define ROTARY_TOOTH_HALF_DEGREES (720u / TRIGGER_TOTAL_TEETH)

static OPENJ7_BIT volatile rotary_plan_ready;
OPENJ7_XDATA volatile uint8_t g_rotary_anchor[2];
static OPENJ7_XDATA volatile uint16_t rotary_offset_q8[2];
static OPENJ7_XDATA volatile uint8_t rotary_channel[4];
static OPENJ7_XDATA volatile uint16_t rotary_dwell;
static OPENJ7_XDATA volatile uint8_t rotary_last_rotor;

void Ignition_Rotary_Reset(void)
{
    rotary_plan_ready = 0u;
    rotary_last_rotor = 2u;
}

#if defined(__SDCC_STACK_AUTO)
/* (interval * offset_q8) >> 8 using four 8-bit products. */
static uint16_t rotary_scale_interval(uint16_t interval, uint16_t offset_q8) __naked
{
    (void)interval;
    (void)offset_q8;
    __asm
        push ar0
        push ar2
        push ar3
        push ar4
        push ar5
        mov a,sp
        add a,#-8
        mov r0,a
        mov a,@r0
        mov r4,a
        inc r0
        mov a,@r0
        mov r5,a
        mov a,dpl
        mov b,r4
        mul ab
        mov r2,b
        mov a,dph
        mov b,r4
        mul ab
        add a,r2
        mov r2,a
        mov a,b
        addc a,#0
        mov r3,a
        mov a,dpl
        mov b,r5
        mul ab
        add a,r2
        mov r2,a
        mov a,b
        addc a,r3
        jc 00010$
        mov r3,a
        mov a,dph
        mov b,r5
        mul ab
        add a,r3
        jc 00010$
        mov dph,a
        mov a,b
        jnz 00010$
        mov dpl,r2
        sjmp 00011$
    00010$:
        mov dptr,#0xffff
    00011$:
        pop ar5
        pop ar4
        pop ar3
        pop ar2
        pop ar0
        ret
    __endasm;
}
#else
static uint16_t rotary_scale_interval(uint16_t interval, uint16_t offset_q8)
{
    uint32_t offset = ((uint32_t)interval * offset_q8) >> 8;
    return offset > 0xFFFFu ? 0xFFFFu : (uint16_t)offset;
}
#endif

static void prepare_rotary_ignition(int8_t advance)
{
    uint8_t split = 0u;
    uint8_t channel;
    uint8_t role_mask = 0u;
    uint8_t tdc = Sync_Crank_TDC_Tooth[0];
    uint8_t first, second;
    uint16_t teeth;
    uint16_t interval = Sensors_Get_DPKV_Interval();
    int16_t maximum_split = (int16_t)advance
        - Calibration_Scalar_J7_183_minimalnyy_realizuemyy_uoz[0];

    if (interval < 16u || g_ignition_dwell_ticks == 0u
        || tdc == 0u || tdc > TRIGGER_TOTAL_TEETH) {
        goto invalid;
    }
    (void)Calibration_Map16_Sample(Map_Ignition_Dwell_Paired_16x16,
        ignition_rpm_q4, g_gtc_gbc_coordinate, &split);
    if (maximum_split <= 0) {
        split = 0u;
    } else if (split > maximum_split) {
        split = (uint8_t)maximum_split;
    }

    /* Три зуба запаса перед началом накопления. Обе опоры сдвигаются
     * одинаково, если одна попала в пропуск или на первый зуб после него. */
    teeth = g_ignition_dwell_ticks / interval + 3u;
    if (advance > 0) {
        teeth += (uint8_t)advance / ROTARY_TOOTH_HALF_DEGREES;
    }
    if (teeth >= ROTARY_HALF_TEETH) {
        goto invalid;
    }
    teeth += CRANK_EDGE_SHIFT;
    first = (uint8_t)(tdc + TRIGGER_TOTAL_TEETH - teeth);
    if (first > TRIGGER_TOTAL_TEETH) {
        first -= TRIGGER_TOTAL_TEETH;
    }
    for (;;) {
        second = first > ROTARY_HALF_TEETH
            ? first - ROTARY_HALF_TEETH : first + ROTARY_HALF_TEETH;
        if (first > 1u && second > 1u
            && first <= TRIGGER_TOTAL_TEETH - TRIGGER_GAP_WIDTH
            && second <= TRIGGER_TOTAL_TEETH - TRIGGER_GAP_WIDTH) {
            break;
        }
        first = first == 1u ? TRIGGER_TOTAL_TEETH : first - 1u;
        ++teeth;
    }
    rotary_plan_ready = 0u;
    for (channel = 0u; channel < 4u; ++channel) {
        uint8_t role = (uint8_t)(Map_Firing_Order[channel] - 1u);
        if (role >= 4u) {
            return;
        }
        rotary_channel[role] = channel;
        role_mask |= (uint8_t)(1u << role);
    }
    if (role_mask != 0x0Fu) {
        return;
    }
    g_rotary_anchor[0] = first;
    g_rotary_anchor[1] = second;
    rotary_offset_q8[0] = (uint16_t)((teeth - CRANK_EDGE_SHIFT) << 8)
        - ((int16_t)advance * 256) / (int16_t)ROTARY_TOOTH_HALF_DEGREES;
    rotary_offset_q8[1] = rotary_offset_q8[0]
        + ((uint16_t)split << 8) / ROTARY_TOOTH_HALF_DEGREES;
    rotary_dwell = g_ignition_dwell_ticks;
    rotary_plan_ready = 1u;
    return;

invalid:
    rotary_plan_ready = 0u;
}

void Ignition_Rotary_Capture(uint16_t capture, uint16_t interval, uint8_t rotor)
{
    uint8_t side;
    uint16_t dwell = rotary_dwell;

    if (!rotary_plan_ready || rotary_last_rotor == rotor) {
        return;
    }
    for (side = 0u; side < 2u; ++side) {
        uint16_t offset = rotary_scale_interval(interval, rotary_offset_q8[side]);
        if (offset < 0x8000u && offset > dwell) {
            HAL_Rotary_Schedule_Pulse((uint8_t)(rotary_channel[rotor + side * 2u] + 4u),
                (uint16_t)(capture + offset), dwell);
        }
    }
    rotary_last_rotor = rotor;
}
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
void Ignition_Set_Source_Inputs(uint8_t use_pressure, uint8_t mode,
    uint8_t rpm_q4, uint8_t throttle_raw, uint8_t pressure_q4,
    uint8_t direct_bit_5a, uint8_t state_6b, uint8_t correction_f802)
{
    ignition_use_pressure = use_pressure;
    ignition_mode = mode;
    ignition_rpm_q4 = rpm_q4;
    ignition_throttle_raw = throttle_raw;
    ignition_pressure_q4 = pressure_q4;
    ignition_direct_bit_5a = direct_bit_5a;
    ignition_state_6b = state_6b;
    ignition_correction_f802 = correction_f802;
    ignition_temperature_inputs_valid = 0u;
    ignition_inputs_valid = 1u;
}

void Ignition_Set_Temperature_Inputs(uint8_t coolant_index,
    uint8_t air_index, uint8_t air_correction_enabled)
{
    ignition_coolant_index = coolant_index;
    ignition_air_index = air_index;
    ignition_air_correction_enabled = air_correction_enabled != 0u;
    ignition_temperature_inputs_valid = 1u;
}
#endif

void Ignition_Set_Dwell_Inputs(uint8_t rpm_q4, uint8_t voltage_q4,
    uint8_t paired_mode)
{
    ignition_dwell_rpm_q4 = rpm_q4;
    ignition_dwell_voltage_q4 = voltage_q4;
#if defined(ROTARY_ENGINE)
    (void)paired_mode;
#else
    g_ignition_paired_mode = paired_mode != 0u;
#endif
    ignition_dwell_inputs_valid = 1u;
}

void Ignition_Set_Production_Inputs(uint8_t rpm_q4,
    uint8_t throttle_raw, uint8_t pressure_q4, uint8_t coolant_index)
{
    uint8_t throttle_zone_index =
        Calibration_Rpm_Runtime32(g_sensor_rpm_raw);

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    ignition_use_pressure = 0u;
    ignition_mode = 0u;
#endif
    ignition_rpm_q4 = rpm_q4;
    ignition_throttle_raw = throttle_raw > 100u ? 100u : throttle_raw;
    ignition_pressure_q4 = pressure_q4;
    /* code_E924: RAM_2B.2 = (THR_CODE > CODE[0x6EEF+RPM_RT_32]).
     * В production throttle_raw передаёт текущий код ДПДЗ; уточнить его
     * тождество rate-limited THR_CODE по Software Bench. */
    ignition_direct_bit_5a = (uint8_t)(throttle_raw
        > Map_J7_275_zona_regulirovaniya_po_drosselyu[throttle_zone_index]);
    ignition_state_6b = 1u;
    ignition_correction_f802 = 0u;
    ignition_coolant_index = coolant_index <
        Map_Ignition_Temperature_Coolant_39_COUNT ? coolant_index :
        (Map_Ignition_Temperature_Coolant_39_COUNT - 1u);
    ignition_air_index = g_sensor_air_temp_code <
        Map_Ignition_Temperature_Air_39_COUNT
        ? g_sensor_air_temp_code
        : (Map_Ignition_Temperature_Air_39_COUNT - 1u);
    ignition_air_correction_enabled =
        Sensors_CTP_Has_Air_Temp_Sensor();
    ignition_temperature_inputs_valid = 1u;
    ignition_inputs_valid = 1u;
}

void Ignition_Set_Start_Override(int8_t raw_advance, uint8_t active)
{
    ignition_start_override_raw = raw_advance;
    ignition_start_override_active = active != 0u ? 1u : 0u;
}

static uint8_t subtract_knock_retard(uint8_t raw_advance)
{
    uint8_t retard = g_knock_retard[0];
    uint8_t max_retard =
        Calibration_Scalar_J7_193_maksimalnoe_smeschenie_uoz_po_d_k[0];

    if (retard > max_retard) {
        retard = max_retard;
    }

    /* ASM limits F938 (only knock retard) before applying other corrections. */
    if (raw_advance <= 0x7Fu) {
        if (retard >= raw_advance) {
            raw_advance = 0u;
        } else {
            raw_advance = (uint8_t)(raw_advance - retard);
        }
        if (g_ignition_launch_retard >= raw_advance) {
            return 0u;
        }
        return (uint8_t)(raw_advance - g_ignition_launch_retard);
    }
    return raw_advance;
}

static int8_t ignition_apply_runtime_limits(int8_t requested)
{
    uint8_t rpm = ignition_rpm_q4;
    uint8_t requested_order = (uint8_t)requested ^ 0x80u;
    uint8_t use_second_limit = (uint8_t)(
        g_sensor_coolant_raw > Calibration_Scalar_J7_186_uslovie_2_go_ogranicheniya_po_temperature[0]
        && g_idle_target_rpm_raw <= Calibration_Scalar_J7_187_uslovie_2_go_ogranicheniya_po_oborotam_khkh[0]
        && g_sensor_vss_speed_raw <= Calibration_Scalar_J7_188_uslovie_2_go_ogranicheniya_po_skorosti[0]
        );
    uint8_t minimum = (uint8_t)
        Calibration_Scalar_J7_183_minimalnyy_realizuemyy_uoz[0] ^ 0x80u;
    uint8_t maximum = (uint8_t)(use_second_limit != 0u
        ? Calibration_Scalar_J7_185_maksimalnyy_realizuemyy_uoz_nomer_2[0]
        : Calibration_Scalar_J7_184_maksimalnyy_realizuemyy_uoz_nomer_1[0])
        ^ 0x80u;
    uint8_t delay_correction = (uint8_t)(
        ((uint16_t)(uint8_t)
            Calibration_Scalar_J7_189_korrektsiya_zaderzhki_uoz_pri_10240_ob_min[0]
            * rpm) >> 8);
    uint8_t rate_period =
        Calibration_Scalar_J7_182_period_skorosti_izmeneniya_uoz[0];

    requested_order = (uint8_t)(requested_order + delay_correction);
    if (requested_order < minimum) {
        requested_order = minimum;
    } else if (requested_order > maximum) {
        requested_order = maximum;
    }

    /* ASM считает период в основном цикле; здесь расчёт УОЗ идёт раз в 20 мс. */
    {
        uint8_t previous_order =
            (uint8_t)ignition_advance_rate_value ^ 0x80u;

        if (requested_order <= previous_order) {
            ignition_advance_rate_value = (int8_t)(requested_order ^ 0x80u);
        } else {
            ++ignition_advance_rate_ticks;
            if (ignition_advance_rate_ticks >= rate_period) {
                uint8_t maximum_step =
                    Calibration_Scalar_J7_181_maks_skorost_izmeneniya_uoz[0];

                ignition_advance_rate_ticks = 0u;
                if ((uint8_t)(requested_order - previous_order)
                        > maximum_step) {
                    previous_order = (uint8_t)(previous_order + maximum_step);
                    ignition_advance_rate_value =
                        (int8_t)(previous_order ^ 0x80u);
                } else {
                    ignition_advance_rate_value =
                        (int8_t)(requested_order ^ 0x80u);
                }
            }
        }
    }
    return ignition_advance_rate_value;
}

void Ignition_Calculate(void)
{
    uint8_t idle_active = g_idle_mode_active != 0u;
    uint8_t load_q4;
    uint8_t value;
    uint8_t correction;
    uint8_t dwell_value;
    uint8_t decel_cut_advance;
    uint8_t integral_index;
    uint8_t idle_delta;
    uint8_t idle_coefficient;
    int8_t integral_offset;
    int16_t integral_error;
    int16_t adjusted_value;
    int16_t idle_rpm_error;
    int16_t idle_uoz_offset;
    uint16_t idle_uoz_product;

    /* Снимок сырых каналов доступен OLT; engineering-scale не назначаем. */
    g_ignition_input_rpm_raw = g_sensor_rpm_raw;

    g_ignition_raw_map_value = 0u;
    g_ignition_correction_f802 = 0u;
    g_ignition_dwell_raw_value = 0u;
    g_ignition_dwell_ticks = 0u;
    /* FNDE9E выдаёт raw byte; градусы и compare ticks здесь не определены. */
    g_ignition_advance_ticks = 0u;
    g_ignition_deadline = 0u;
#if !defined(ROTARY_ENGINE)
    clear_ignition_compare_deadlines();
#endif

    if (g_overheat_cut_active != 0u) {
#if defined(ROTARY_ENGINE)
        rotary_plan_ready = 0u;
#endif
        return;
    }

    if (ignition_dwell_inputs_valid != 0u) {
        uint8_t dwell_valid;

#if !defined(ROTARY_ENGINE)
        if (g_ignition_paired_mode != 0u) {
            dwell_valid = Calibration_Map16_Sample(
                Map_Ignition_Dwell_Paired_16x16,
                ignition_dwell_rpm_q4, ignition_dwell_voltage_q4,
                &dwell_value);
        } else {
#endif
            dwell_valid = Calibration_Map16_Sample(
                Map_Ignition_Dwell_16x16, ignition_dwell_rpm_q4,
                ignition_dwell_voltage_q4, &dwell_value);
#if !defined(ROTARY_ENGINE)
        }
#endif
        if (dwell_valid != 0u) {
            g_ignition_dwell_raw_value = dwell_value;
            /* SPEC-ign-002: raw t becomes floor(21*t/2), still timer-domain. */
            g_ignition_dwell_ticks = (uint16_t)(
                ((uint16_t)dwell_value * 21u) / 2u);
        }
    }

    if (ignition_start_override_active != 0u) {
#if defined(ROTARY_ENGINE)
        uint8_t raw_advance = (uint8_t)ignition_start_override_raw;
#else
        int16_t start_advance = (int16_t)ignition_start_override_raw;
        uint8_t raw_advance = start_advance > 0
            ? (uint8_t)start_advance
            : 0u;
#endif

        raw_advance = subtract_knock_retard(raw_advance);
        g_ignition_raw_map_value = raw_advance;
#if defined(ROTARY_ENGINE)
        prepare_rotary_ignition((int8_t)raw_advance);
#else
        /* TODO: Stage 4 — startup raw-byte-to-angle/timer scale. */
        g_ignition_advance_ticks = (uint16_t)raw_advance * 2u;
        g_ignition_deadline = (uint16_t)(HAL_Timer2_Get()
            + g_ignition_advance_ticks);
        update_ignition_compare_deadlines();
#endif
        ignition_advance_rate_value = (int8_t)raw_advance;
        ignition_advance_rate_ticks = 0u;
        return;
    }

    if (ignition_inputs_valid == 0u) {
        return;
    }
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    if (ignition_use_pressure > 1u) {
        return;
    }
#endif

    correction = ignition_correction_f802;
    if (ignition_temperature_inputs_valid != 0u) {
        if (ignition_coolant_index >=
            Map_Ignition_Temperature_Coolant_39_COUNT) {
            return;
        }

        /* code_42E0 берёт байт коррекции ОЖ непосредственно по TWAT_RT. */
        correction = (uint8_t)Map_Ignition_Temperature_Coolant_39[
            ignition_coolant_index];
        if (ignition_air_correction_enabled != 0u) {
            if (ignition_air_index >=
                Map_Ignition_Temperature_Air_39_COUNT) {
                return;
            }

            /* При Hardware.4 исходник складывает байты по модулю 256. */
            correction = (uint8_t)(correction
                + (uint8_t)Map_Ignition_Temperature_Air_39[
                    ignition_air_index]);
        }
    }
    g_ignition_correction_f802 = correction;

    if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_THROTTLE_SENSOR) != 0u
            || Diagnostics_Is_DTC_Active(OPENJ7_DTC_MAF_SENSOR) != 0u) {
        /* CODE[0x7877] использует координату циклового наполнения GBC_RT. */
        load_q4 = g_gtc_gbc_coordinate;
        if (Calibration_Map16_Sample(Map_Ignition_Emergency_16x16,
                ignition_rpm_q4, load_q4, &value) == 0u) {
            return;
        }
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    } else if (ignition_use_pressure != 0u) {
#else
    } else if (Sensors_CTP_Ignition_Pressure_Mode_Enabled() != 0u) {
#endif
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
        /* Режим 0x12 обслуживает capture-reader и здесь не подменяется ROM. */
        if (ignition_mode == 0x12u) {
            return;
        }
#endif
        load_q4 = ignition_pressure_q4;
        if (Calibration_Map16_Sample(Map_Ignition_Pressure_16x16,
                ignition_rpm_q4, load_q4, &value) == 0u) {
            return;
        }
    } else {
        /* Режим 0x05 обслуживает capture-reader и здесь не подменяется ROM. */
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
        if (ignition_mode == 0x05u
            || Calibration_Throttle_Quantize(ignition_throttle_raw,
                &load_q4) == 0u) {
#else
        if (Calibration_Throttle_Quantize(ignition_throttle_raw,
                &load_q4) == 0u) {
#endif
            return;
        }
        if (Calibration_Map16_Sample(Map_Ignition_Throttle_16x16,
                ignition_rpm_q4, load_q4, &value) == 0u) {
            return;
        }
    }

    /* ASM code_4C66 selects map 0x6FC4 after its decel-cut delay state. */
    if (Cutoff_Get_Decel_Ignition_Advance(g_ignition_input_rpm_raw,
            &decel_cut_advance) != 0u) {
        value = decel_cut_advance;
    }

    /* SPEC-ign-003: условное вычитание с байтовым переполнением. */
    if (ignition_direct_bit_5a != 0u || ignition_state_6b == 0u) {
        value = (uint8_t)(value - correction);
    }

    if (idle_active != 0u
            && ignition_coolant_index <
                Map_J7_036_korrektsiya_uoz_na_khkh_COUNT) {
        uint8_t rpm_index = Calibration_Rpm_Runtime32(
            g_ignition_input_rpm_raw);
        uint8_t idle_base = (uint8_t)Map_J7_035_uoz_na_khkh[rpm_index];
        uint8_t coolant_correction = (uint8_t)
            Map_J7_036_korrektsiya_uoz_na_khkh[
                ignition_coolant_index];

        /* GET_UOZ_XX: byte subtraction followed downstream by byte addition.
         * TODO: Stage 4 — reproduce the source DEV_FLAGS.2 inhibit exactly. */
        value = (uint8_t)(value + (uint8_t)(idle_base
            - coolant_correction));

        /* CALC_DUOZ_REGXX: мёртвая зона, коэффициент по знаку и пределы. */
        idle_rpm_error = (int16_t)((uint16_t)g_idle_target_rpm_raw * 10u)
            - (int16_t)g_sensor_rpm_raw;
        idle_rpm_error /= 10;
        idle_delta = idle_rpm_error > 255 || idle_rpm_error < -255
            ? 0xFFu : (uint8_t)(idle_rpm_error < 0
                ? -idle_rpm_error : idle_rpm_error);
        if (idle_delta > Calibration_Scalar_J7_070_zona_nechuvstvitelnosti[0]) {
            idle_delta = (uint8_t)(idle_delta
                - Calibration_Scalar_J7_070_zona_nechuvstvitelnosti[0]);
            idle_coefficient = idle_rpm_error >= 0
                ? Calibration_Scalar_J7_071_proportsionalnyy_koeffitsient_1[0]
                : Calibration_Scalar_J7_072_proportsionalnyy_koeffitsient_2[0];
            idle_uoz_product = (uint16_t)idle_delta * idle_coefficient;
            idle_uoz_offset = (int16_t)(idle_uoz_product >> 5);
            if (idle_rpm_error < 0) {
                idle_uoz_offset = (int16_t)-idle_uoz_offset;
            }
            if (idle_uoz_offset <
                    Calibration_Scalar_J7_073_minimalnoe_smeschenie_uoz[0]) {
                idle_uoz_offset =
                    Calibration_Scalar_J7_073_minimalnoe_smeschenie_uoz[0];
            } else if (idle_uoz_offset >
                    Calibration_Scalar_J7_074_maksimalnoe_smeschenie_uoz[0]) {
                idle_uoz_offset =
                    Calibration_Scalar_J7_074_maksimalnoe_smeschenie_uoz[0];
            }
            value = (uint8_t)(value + (uint8_t)idle_uoz_offset);
        }
    }

    if (idle_active != 0u
            && g_sensor_vehicle_moving != 0u
            && Sensor_Get_Coolant_Temperature_Code()
                < Calibration_Scalar_J7_037_temperatura_aktivatsii_uoz_pri_dvizhenii[0]) {
        uint8_t fill_index = (uint8_t)(g_gtc_gbc_coordinate >> 3);

        if (fill_index >= Map_J7_038_uoz_na_khkh_pri_dvizhenii_COUNT) {
            fill_index = Map_J7_038_uoz_na_khkh_pri_dvizhenii_COUNT - 1u;
        }
        /* В ASM знаковая поправка по наполнению складывается по модулю 256. */
        value = (uint8_t)(value
            + (uint8_t)Map_J7_038_uoz_na_khkh_pri_dvizhenii[fill_index]);
    }

    integral_error = Idle_Get_Integral_Error();
    if (integral_error < 0) {
        integral_index = (uint8_t)((-integral_error) >> 7);
        if (integral_index >= Map_J7_077_integralnoe_smeschenie_uoz_2_COUNT) {
            integral_index = Map_J7_077_integralnoe_smeschenie_uoz_2_COUNT - 1u;
        }
        integral_offset = Map_J7_077_integralnoe_smeschenie_uoz_2[
            integral_index];
    } else {
        integral_index = (uint8_t)(integral_error >> 7);
        if (integral_index >= Map_J7_076_integralnoe_smeschenie_uoz_1_COUNT) {
            integral_index = Map_J7_076_integralnoe_smeschenie_uoz_1_COUNT - 1u;
        }
        integral_offset = Map_J7_076_integralnoe_smeschenie_uoz_1[
            integral_index];
    }
    adjusted_value = (int16_t)value + integral_offset;
    if (adjusted_value < 0) {
        value = 0u;
    } else if (adjusted_value > 0xFF) {
        value = 0xFFu;
    } else {
        value = (uint8_t)adjusted_value;
    }

    correction = Gtc_Update_Dynamic_Ignition_Correction(
        Calibration_Rpm_Runtime32(g_ignition_input_rpm_raw),
        Sensor_Get_Coolant_Temperature_Code());
    adjusted_value = (int16_t)(int8_t)value - correction
        - g_gtc_acceleration_ignition_retard;
    if (adjusted_value < -128) {
        value = 0x80u;
    } else {
        value = (uint8_t)(int8_t)adjusted_value;
    }

    value = (uint8_t)ignition_apply_runtime_limits((int8_t)value);

    value = subtract_knock_retard(value);

    g_ignition_raw_map_value = value;
#if defined(ROTARY_ENGINE)
    prepare_rotary_ignition((int8_t)value);
#else
    /* TODO: Stage 4 — коэффициент raw byte к Timer 2 ticks не подтверждён.
     * K=2 — только временное приближение для software bench. */
    g_ignition_advance_ticks = (uint16_t)value * 2u;
    g_ignition_deadline = (uint16_t)(HAL_Timer2_Get()
        + g_ignition_advance_ticks);
    update_ignition_compare_deadlines();
#endif
}

