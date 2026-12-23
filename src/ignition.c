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
#include "openj7/ccu_event_value.h"
#include "openj7/ignition_gear_correction.h"
#include "sensors.h"
#include "start.h"

OPENJ7_XDATA volatile uint16_t g_ignition_advance_ticks;
OPENJ7_XDATA volatile uint16_t g_ignition_dwell_ticks;
OPENJ7_XDATA volatile uint16_t g_ignition_active_dwell_ticks;
OPENJ7_XDATA volatile uint16_t g_ignition_deadline;
OPENJ7_XDATA volatile uint8_t g_ignition_raw_map_value;
#if defined(OPENJ7_FUNCTION_PROBE)
OPENJ7_XDATA uint8_t ignition_probe_d62;
#endif
OPENJ7_XDATA volatile uint8_t g_ignition_dwell_raw_value;
OPENJ7_XDATA volatile uint16_t g_ignition_input_rpm_raw;
static OPENJ7_BIT ignition_runtime_override_active;
static OPENJ7_XDATA uint8_t ignition_runtime_override_raw;

static void ignition_publish_active_dwell(uint16_t dwell);

#if !defined(ROTARY_ENGINE)
OPENJ7_BIT volatile g_ignition_paired_mode;

#if !defined(__SDCC)
static uint16_t ignition_divide_6(uint8_t value)
{
    return (uint16_t)(((uint16_t)(value / 6u) << 8) | (value % 6u));
}

static uint8_t ignition_multiply_123_high(uint8_t value)
{
    return (uint8_t)(((uint16_t)value * 123u) >> 8);
}
#endif

static OPENJ7_CODE_CONST const uint8_t ignition_event_fraction[12] = {
    0x80u, 0x8Bu, 0x95u, 0xA0u, 0xABu, 0xB5u,
    0xC0u, 0xCBu, 0xD5u, 0xE0u, 0xEBu, 0xF5u
};
static OPENJ7_XDATA uint8_t ignition_event_records[2][16];
static OPENJ7_XDATA uint16_t ignition_event_dwell[2];
static OPENJ7_XDATA uint8_t ignition_event_flags[2];
static OPENJ7_XDATA uint8_t ignition_event_switch[2];
static OPENJ7_XDATA volatile uint8_t ignition_active_record;
static OPENJ7_XDATA uint8_t ignition_active_events[8];
static OPENJ7_XDATA uint8_t ignition_work_bank;
static OPENJ7_XDATA uint8_t ignition_work_raw_advance;
static OPENJ7_XDATA uint8_t ignition_work_dwell_raw;
static OPENJ7_XDATA uint8_t ignition_work_angle_base;
static OPENJ7_XDATA uint8_t ignition_work_fraction_index;
static OPENJ7_XDATA uint8_t ignition_work_fraction;
static OPENJ7_XDATA uint8_t ignition_work_control_zone;
static OPENJ7_XDATA uint8_t ignition_work_retard_base;
static OPENJ7_XDATA volatile uint16_t ignition_edge_capture;
static OPENJ7_XDATA volatile uint16_t ignition_edge_interval;
static OPENJ7_XDATA volatile uint8_t ignition_edge_position;
static OPENJ7_XDATA volatile uint8_t ignition_edge_r7;
static OPENJ7_XDATA volatile uint8_t ignition_edge_phase;
static OPENJ7_CODE_CONST const uint8_t ignition_unpaired_channels[8] = {
    0x00u, 0x80u, 0x00u, 0x10u, 0x40u, 0x00u, 0x20u, 0x00u
};
static OPENJ7_XDATA uint8_t ignition_phase_selector;
static OPENJ7_XDATA uint8_t ignition_active_flags;
static OPENJ7_XDATA uint8_t ignition_ram68;
static OPENJ7_XDATA uint8_t ignition_ram69;
static OPENJ7_BIT ignition_event_records_valid;
static OPENJ7_BIT ignition_scheduler_initialized;

#if defined(__SDCC)
static void ignition_schedule_active_events(void) __naked
{
    __asm
        mov     r7,#0x00
IGNEDGE_SLOT_LOOP:
        mov     a,r7
        add     a,r7
        add     a,#_ignition_active_events
        mov     dpl,a
        clr     a
        addc    a,#(_ignition_active_events >> 8)
        mov     dph,a
        movx    a,@dptr
        mov     r6,a
        mov     dptr,#_ignition_edge_position
        movx    a,@dptr
        cjne    a,ar6,IGNEDGE_POSITION_MISMATCH
        sjmp    IGNEdge_POSITION_MATCH
IGNEDGE_POSITION_MISMATCH:
        ljmp    IGNEDGE_SKIP_SLOT
IGNEdge_POSITION_MATCH:

        mov     a,r7
        jnb     acc.0,IGNEDGE_SELECT_CHANNELS
        mov     dptr,#_ignition_active_flags
        movx    a,@dptr
        jnb     acc.0,IGNEDGE_SELECT_CHANNELS
        ljmp    IGNEDGE_SKIP_SLOT
IGNEDGE_SELECT_CHANNELS:
        mov     a,r7
        jnb     acc.0,IGNEDGE_CHECK_PAIRED
        sjmp    IGNEdge_PAIR_CHANNELS
IGNEDGE_CHECK_PAIRED:
        jnb     _g_ignition_paired_mode,IGNEDGE_UNPAIRED_CHANNELS
IGNEdge_PAIR_CHANNELS:
        mov     a,r7
        clr     c
        subb    a,#0x02
        jc      IGNEdge_PAIR_FIRST
        mov     r6,#0x60
        sjmp    IGNEdge_CHANNEL_READY
IGNEdge_PAIR_FIRST:
        mov     r6,#0x90
        sjmp    IGNEdge_CHANNEL_READY
IGNEDGE_UNPAIRED_CHANNELS:
        mov     dptr,#_ignition_phase_selector
        movx    a,@dptr
        mov     r5,a
        mov     a,r7
        clr     c
        subb    a,#0x02
        jc      IGNEdge_UNPAIRED_INDEX_READY
        mov     a,r5
        add     a,#0x04
        mov     r5,a
IGNEdge_UNPAIRED_INDEX_READY:
        mov     dptr,#_ignition_unpaired_channels
        mov     a,r5
        movc    a,@a+dptr
        mov     r6,a
IGNEdge_CHANNEL_READY:
        mov     a,r6
        jz      IGNEDGE_SKIP_SLOT

        push    ar7
        push    ar6
        mov     a,r7
        add     a,r7
        inc     a
        add     a,#_ignition_active_events
        mov     dpl,a
        clr     a
        addc    a,#(_ignition_active_events >> 8)
        mov     dph,a
        movx    a,@dptr
        push    acc
        mov     dptr,#_ignition_edge_interval
        movx    a,@dptr
        push    acc
        inc     dptr
        movx    a,@dptr
        push    acc
        mov     dptr,#_ignition_edge_capture
        movx    a,@dptr
        mov     r0,a
        inc     dptr
        movx    a,@dptr
        mov     r1,a
        mov     dpl,r0
        mov     dph,r1
        lcall   _openj7_ccu_event_compare_value
        dec     sp
        dec     sp
        dec     sp
        pop     ar6
        pop     ar7
        mov     r3,dpl
        mov     r4,dph

        mov     a,r7
        jnb     acc.0,IGNEDGE_EVEN_OUTPUT
        mov     r2,#0x01
        sjmp    IGNEdge_ARM_COMPARE
IGNEDGE_EVEN_OUTPUT:
        mov     dptr,#_ignition_ram68
        movx    a,@dptr
        jnz     IGNEdge_OUTPUT_LOW
        mov     r2,#0x02
        sjmp    IGNEdge_ARM_COMPARE
IGNEdge_OUTPUT_LOW:
        mov     r2,#0x00
IGNEdge_ARM_COMPARE:
        push    ar7
        push    ar2
        push    ar3
        push    ar4
        mov     dpl,r6
        lcall   _HAL_Ignition_Arm_Compare
        dec     sp
        dec     sp
        dec     sp
        pop     ar7

        mov     a,r7
        jb      acc.0,IGNEDGE_SKIP_SLOT
        mov     dptr,#_ignition_active_flags
        movx    a,@dptr
        anl     a,#0x01
        mov     dpl,a
        push    ar7
        lcall   _HAL_Ignition_Set_Compare_Interrupt
        pop     ar7

IGNEDGE_SKIP_SLOT:
        inc     r7
        cjne    r7,#0x04,IGNEDGE_MORE_SLOTS
        ret
IGNEDGE_MORE_SLOTS:
        ljmp    IGNEDGE_SLOT_LOOP
    __endasm;
}
#else
static void ignition_schedule_active_events(void)
{
    uint8_t slot;
    uint8_t channels;
    uint8_t output_level;
    uint16_t compare;

    for (slot = 0u; slot < 4u; ++slot) {
        if (ignition_edge_position != ignition_active_events[slot * 2u]) {
            continue;
        }
        if ((slot & 1u) != 0u && (ignition_active_flags & 0x01u) != 0u) {
            continue;
        }
        if ((slot & 1u) != 0u || g_ignition_paired_mode != 0u) {
            channels = slot < 2u ? 0x90u : 0x60u;
        } else {
            uint8_t phase_index = (uint8_t)(ignition_phase_selector
                + (slot >= 2u ? 4u : 0u));
            channels = ignition_unpaired_channels[phase_index];
        }
        if (channels == 0u) {
            continue;
        }
        compare = openj7_ccu_event_compare_value(ignition_edge_capture,
            ignition_edge_interval, ignition_active_events[slot * 2u + 1u]);
        output_level = (slot & 1u) != 0u ? 1u
            : (ignition_ram68 != 0u ? 0u : 2u);
        HAL_Ignition_Arm_Compare(channels, compare, output_level);
        if ((slot & 1u) == 0u) {
            HAL_Ignition_Set_Compare_Interrupt(
                (uint8_t)(ignition_active_flags & 0x01u));
        }
    }
}
#endif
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

uint8_t Ignition_Runtime_Override_Apply(uint8_t operation,
    uint8_t raw_advance)
{
    if (operation == 0u) {
        uint8_t current = ignition_runtime_override_active != 0u
            ? ignition_runtime_override_raw : g_ignition_raw_map_value;

        ignition_runtime_override_active = 0u;
        return current;
    }
    if (operation == 1u) {
        return ignition_runtime_override_active != 0u
            ? ignition_runtime_override_raw : g_ignition_raw_map_value;
    } else if (operation == 7u) {
        ignition_runtime_override_raw = raw_advance;
        ignition_runtime_override_active = 1u;
        g_ignition_raw_map_value = raw_advance;
        return raw_advance;
    }

    return g_ignition_raw_map_value;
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

#if !defined(ROTARY_ENGINE)
#if defined(__SDCC)
static void ignition_clear_active_event_slots(void) __naked
{
    __asm
        mov     dptr,#_ignition_active_events
        mov     r7,#0x08
        clr     a
IGNCLEAR_ACTIVE_EVENTS:
        movx    @dptr,a
        inc     dptr
        djnz    r7,IGNCLEAR_ACTIVE_EVENTS
        ret
    __endasm;
}
#else
static void ignition_clear_active_event_slots(void)
{
    uint8_t i;
    for (i = 0u; i < 8u; ++i) {
        ignition_active_events[i] = 0u;
    }
}
#endif

static void ignition_scheduler_initialize(void)
{
    if (ignition_scheduler_initialized != 0u) {
        return;
    }
    ignition_active_record = 0u;
    ignition_event_records_valid = 0u;
    ignition_ram68 = 0xFFu;
    ignition_ram69 = 0xFFu;
    ignition_phase_selector = 0u;
    ignition_publish_active_dwell(0u);
    ignition_active_flags = 0u;
    ignition_clear_active_event_slots();
    ignition_scheduler_initialized = 1u;
}

#if defined(__SDCC)
static void ignition_build_event_records_rows(void) __naked
{
    __asm
        push    ar2
        push    ar5
        ; DPTR хранит выходной указатель, R0/R1 — его сохранённую копию.
        mov     dptr,#_ignition_work_bank
        movx    a,@dptr
        jz      IGNROW_BANK0
        mov     dptr,#_ignition_event_records
        mov     a,dpl
        add     a,#0x10
        mov     dpl,a
        mov     a,dph
        addc    a,#0x00
        mov     dph,a
        sjmp    IGNROW_PTR_READY
IGNROW_BANK0:
        mov     dptr,#_ignition_event_records
IGNROW_PTR_READY:
        mov     a,dpl
        mov     r0,a
        mov     a,dph
        mov     r1,a
        mov     dptr,#_ignition_work_fraction_index
        movx    a,@dptr
        mov     r6,a
        mov     dptr,#_ignition_work_fraction
        movx    a,@dptr
        mov     r7,a
        mov     r2,#0x00
IGNROW_LOOP:
        mov     a,r2
        jnb     acc.0,IGNROW_EVEN
        mov     r3,#0x11
        sjmp    IGNROW_BASE_READY
IGNROW_EVEN:
        mov     r3,#0x2f
IGNROW_BASE_READY:
        mov     dptr,#_g_knock_retard
        mov     a,r2
        add     a,dpl
        mov     dpl,a
        mov     a,dph
        addc    a,#0x00
        mov     dph,a
        movx    a,@dptr
        mov     r5,a
        mov     dptr,#_ignition_work_retard_base
        movx    a,@dptr
        mov     r4,a
        mov     a,r5
        clr     c
        subb    a,r4
        jnc     IGNROW_RETARD_READY
        clr     a
IGNROW_RETARD_READY:
        mov     r5,a
        mov     dptr,#_ignition_work_angle_base
        movx    a,@dptr
        mov     r4,a
        mov     dptr,#_ignition_work_control_zone
        movx    a,@dptr
        jz      IGNROW_ANGLE_READY
        mov     a,r4
        add     a,r5
        mov     r4,a
IGNROW_ANGLE_READY:
        mov     a,r4
        clr     c
        subb    a,#0x84
        jnc     IGNROW_DIVIDE
        mov     a,r3
        add     a,#0x27
        mov     r3,a
        mov     a,r4
        add     a,#0xfc
        mov     r4,a
IGNROW_DIVIDE:
        mov     a,r4
        mov     b,#0x0c
        div     ab
        mov     r4,a
        mov     a,r3
        add     a,r4
        cjne    a,#0x3c,IGNROW_WRAP_BASE
IGNROW_WRAP_BASE:
        jc      IGNROW_BASE_WRAPPED
        clr     c
        subb    a,#0x3c
IGNROW_BASE_WRAPPED:
        mov     r3,a
        mov     a,b
        clr     c
        subb    a,r7
        jnc     IGNROW_DELTA_READY
        mov     a,b
        add     a,#0x0c
        clr     c
        subb    a,r7
        mov     r5,a
        dec     r3
        mov     a,r3
        cjne    a,#0xff,IGNROW_DELTA_UNDERFLOW_FIXED
        mov     r3,#0x3b
IGNROW_DELTA_UNDERFLOW_FIXED:
        mov     a,r5
IGNROW_DELTA_READY:
        mov     dptr,#_ignition_event_fraction
        movc    a,@a+dptr
        mov     r5,a
        mov     a,r3
        clr     c
        subb    a,r6
        jnc     IGNROW_FIRST_READY
        add     a,#0x3c
IGNROW_FIRST_READY:
        mov     r4,a
        mov     a,b
        mov     dptr,#_ignition_event_fraction
        movc    a,@a+dptr
        mov     b,a
        mov     a,r0
        mov     dpl,a
        mov     a,r1
        mov     dph,a
        mov     a,r4
        movx    @dptr,a
        inc     dptr
        mov     a,r5
        movx    @dptr,a
        inc     dptr
        mov     a,r3
        movx    @dptr,a
        inc     dptr
        mov     a,b
        movx    @dptr,a
        inc     dptr
        mov     a,dpl
        mov     r0,a
        mov     a,dph
        mov     r1,a
        inc     r2
        cjne    r2,#0x04,IGNROW_REPEAT
        pop     ar5
        pop     ar2
        ret
IGNROW_REPEAT:
        ljmp    IGNROW_LOOP
    __endasm;
}
#else
static void ignition_build_event_records_rows(void)
{
    uint8_t i;
    for (i = 0u; i < 4u; ++i) {
        uint8_t base = (i & 1u) != 0u ? 0x11u : 0x2Fu;
        uint8_t knock_retard = g_knock_retard[i];
        uint8_t delta_retard = knock_retard > ignition_work_retard_base
            ? (uint8_t)(knock_retard - ignition_work_retard_base) : 0u;
        uint8_t angle = ignition_work_angle_base;
        uint8_t quotient;
        uint8_t remainder;
        uint8_t first_base;
        uint8_t delta;
        uint8_t offset = (uint8_t)(i * 4u);

        if (ignition_work_control_zone != 0u) {
            angle = (uint8_t)(angle + delta_retard);
        }
        if (angle < 0x84u) {
            base = (uint8_t)(base + 0x27u);
            angle = (uint8_t)(angle - 4u);
        }
        quotient = (uint8_t)(angle / 12u);
        remainder = (uint8_t)(angle % 12u);
        base = (uint8_t)(base + quotient);
        if (base >= 60u) {
            base = (uint8_t)(base - 60u);
        }
        first_base = base;
        if (remainder < ignition_work_fraction) {
            delta = (uint8_t)(remainder + 12u - ignition_work_fraction);
            first_base = first_base == 0u ? 59u
                : (uint8_t)(first_base - 1u);
        } else {
            delta = (uint8_t)(remainder - ignition_work_fraction);
        }
        ignition_event_records[ignition_work_bank][offset] =
            first_base >= ignition_work_fraction_index
                ? (uint8_t)(first_base - ignition_work_fraction_index)
                : (uint8_t)(first_base + 60u
                    - ignition_work_fraction_index);
        ignition_event_records[ignition_work_bank][(uint8_t)(offset + 1u)] =
            ignition_event_fraction[delta];
        ignition_event_records[ignition_work_bank][(uint8_t)(offset + 2u)] =
            base;
        ignition_event_records[ignition_work_bank][(uint8_t)(offset + 3u)] =
            ignition_event_fraction[remainder];
    }
}
#endif

#if defined(__SDCC)
static void ignition_build_event_records_asm(void) __naked
{
    __asm
        ; code_51A8 строит запись заранее, пока ISR использует другой банк.
        mov     dptr,#_g_gtc_acceleration_ignition_retard
        movx    a,@dptr
        mov     dptr,#_ignition_work_retard_base
        movx    @dptr,a
        lcall   _Knock_Update_Ignition_State
        mov     dptr,#_ignition_work_control_zone
        mov     a,dpl
        movx    @dptr,a
        lcall   _ignition_scheduler_initialize

        mov     dptr,#_ignition_active_record
        movx    a,@dptr
        xrl     a,#0x01
        mov     r7,a
        mov     dptr,#_ignition_work_bank
        movx    @dptr,a

        lcall   _Sensors_Get_DPKV_Interval
        mov     r2,dpl
        mov     r3,dph
        mov     a,r2
        orl     a,r3
        jnz     IGNPROD_DIVIDE
        mov     r4,#0x00
        sjmp    IGNPROD_RPM_READY
IGNPROD_DIVIDE:
        push    ar2
        push    ar3
        mov     dpl,#0x30
        mov     dph,#0x82
        lcall   __divuint
        dec     sp
        dec     sp
        mov     r4,dpl
        mov     a,dph
        jz      IGNPROD_RPM_READY
        mov     r4,#0xFF
IGNPROD_RPM_READY:
        mov     a,r4
        mov     r1,a

        mov     dptr,#_g_state_2a3
        movx    a,@dptr
        jz      IGNPROD_SCALE_RPM
        mov     r2,#0x00
        mov     a,r4
        mov     r3,a
        sjmp    IGNPROD_SCALE_READY
IGNPROD_SCALE_RPM:
        mov     dptr,#_g_sensor_rpm_raw
        movx    a,@dptr
        mov     r2,a
        inc     dptr
        movx    a,@dptr
        mov     r3,a
IGNPROD_SCALE_READY:
        mov     dptr,#_ignition_work_dwell_raw
        movx    a,@dptr
        mov     r6,a
        mov     b,r6
        mov     a,r2
        mul     ab
        mov     r5,b
        mov     b,r6
        mov     a,r3
        mul     ab
        mov     r4,a
        mov     a,b
        jnz     IGNPROD_SCALE_SATURATE
        mov     a,r5
        add     a,r4
        jnc     IGNPROD_SCALE_READY_BYTE
IGNPROD_SCALE_SATURATE:
        mov     a,#0xFF
IGNPROD_SCALE_READY_BYTE:
        mov     b,#0x7B
        mul     ab
        mov     r5,b

        mov     r2,#0x00
        mov     r4,#0x06
        jnb     _g_ignition_paired_mode,IGNPROD_UNPAIRED
        mov     r4,#0x0E
        sjmp    IGNPROD_MINIMUM_READY
IGNPROD_UNPAIRED:
        mov     a,r5
        clr     c
        subb    a,#0x0E
        jnc     IGNPROD_MINIMUM_READY
        mov     r2,#0x01
IGNPROD_MINIMUM_READY:
        mov     a,r5
        clr     c
        subb    a,r4
        jnc     IGNPROD_MINIMUM_APPLIED
        mov     a,r4
        mov     r5,a
IGNPROD_MINIMUM_APPLIED:
        mov     a,r5
        clr     c
        subb    a,#0xAF
        jc      IGNPROD_MAXIMUM_READY
        mov     r5,#0xAE
IGNPROD_MAXIMUM_READY:
        mov     b,#0x06
        mov     a,r5
        div     ab
        cjne    a,#0x08,IGNPROD_FRACTION_COMPARE
IGNPROD_FRACTION_COMPARE:
        jc      IGNPROD_FRACTION_INDEX_READY
        mov     a,#0x07
IGNPROD_FRACTION_INDEX_READY:
        mov     dptr,#_ignition_work_fraction_index
        movx    @dptr,a
        mov     a,b
        rl      a
        mov     dptr,#_ignition_work_fraction
        movx    @dptr,a

        mov     dptr,#_Calibration_Scalar_J7_189_korrektsiya_zaderzhki_uoz_pri_10240_ob_min
        clr     a
        movc    a,@a+dptr
        mov     b,a
        mov     a,r1
        mul     ab
        mov     r5,b
        mov     dptr,#_ignition_work_raw_advance
        movx    a,@dptr
        add     a,r5
        mov     r5,a
        mov     a,#0x90
        clr     c
        subb    a,r5
        mov     dptr,#_ignition_work_angle_base
        movx    @dptr,a

        lcall   _ignition_build_event_records_rows

        mov     dptr,#_g_ignition_dwell_ticks
        movx    a,@dptr
        mov     r3,a
        inc     dptr
        movx    a,@dptr
        mov     r4,a
        mov     dptr,#_ignition_work_bank
        movx    a,@dptr
        mov     r7,a
        rl      a
        add     a,#_ignition_event_dwell
        mov     dpl,a
        clr     a
        addc    a,#(_ignition_event_dwell >> 8)
        mov     dph,a
        mov     a,r3
        movx    @dptr,a
        inc     dptr
        mov     a,r4
        movx    @dptr,a

        mov     a,r2
        jnb     _g_launch_active,IGNPROD_FLAGS_READY
        orl     a,#0x02
IGNPROD_FLAGS_READY:
        ; A сейчас содержит флаги; адрес массива вычисляется отдельно.
        mov     r5,a
        mov     dptr,#_ignition_event_flags
        mov     a,r7
        add     a,dpl
        mov     dpl,a
        mov     a,#0x00
        addc    a,dph
        mov     dph,a
        mov     a,r5
        movx    @dptr,a

        mov     dptr,#_ignition_work_fraction_index
        movx    a,@dptr
        mov     r5,a
        mov     a,#0x18
        clr     c
        subb    a,r5
        mov     r5,a
        mov     dptr,#_ignition_event_switch
        mov     a,r7
        add     a,dpl
        mov     dpl,a
        clr     a
        addc    a,dph
        mov     dph,a
        mov     a,r5
        movx    @dptr,a

        mov     dptr,#_ignition_active_record
        mov     a,r7
        movx    @dptr,a
        setb    _ignition_event_records_valid
        ret
    __endasm;
}

static void ignition_build_event_records(uint8_t raw_advance,
    uint8_t dwell_raw)
{
    ignition_work_raw_advance = raw_advance;
    ignition_work_dwell_raw = dwell_raw;
    ignition_build_event_records_asm();
}
#else
static void ignition_build_event_records(uint8_t raw_advance,
    uint8_t dwell_raw)
{
    uint16_t rpm = g_sensor_rpm_raw;
    uint16_t scale;
    uint16_t interval;
    uint16_t low_product;
    uint16_t high_product;
    uint16_t scaled;
    uint16_t rpm_index;
    uint16_t angle_product;
    uint16_t unclamped;
    uint16_t div_result;
    uint8_t bank;
    uint8_t minimum;
    uint8_t low_zone;
    uint8_t fraction_index;
    uint8_t fraction;
    uint8_t k;
    uint8_t retard_base = g_gtc_acceleration_ignition_retard;
    uint8_t control_zone = Knock_Update_Ignition_State();

    ignition_scheduler_initialize();
    bank = (uint8_t)(ignition_active_record ^ 1u);
    interval = Sensors_Get_DPKV_Interval();
    rpm_index = interval != 0u ? (uint16_t)(33328u / interval) : 0u;
    if (rpm_index > 0xFFu) {
        rpm_index = 0xFFu;
    }
    if (g_state_2a3 != 0u) {
        scale = rpm_index;
    } else {
        scale = rpm;
    }
    low_product = (uint16_t)(uint8_t)scale * dwell_raw;
    high_product = (uint16_t)(scale >> 8) * dwell_raw;
    scaled = (uint16_t)((low_product >> 8) + high_product);
    if (scaled > 0xFFu) {
        scaled = 0xFFu;
    }
    unclamped = ignition_multiply_123_high((uint8_t)scaled);
    minimum = g_ignition_paired_mode != 0u ? 14u : 6u;
    low_zone = minimum == 6u && unclamped < 14u ? 1u : 0u;
    if (unclamped < minimum) {
        unclamped = minimum;
    }
    if (unclamped > 174u) {
        unclamped = 174u;
    }
    div_result = ignition_divide_6((uint8_t)unclamped);
    fraction_index = (uint8_t)(div_result >> 8);
    if (fraction_index > 7u) {
        fraction_index = 7u;
    }
    fraction = (uint8_t)((uint8_t)div_result * 2u);
    angle_product = (uint16_t)(uint8_t)
        Calibration_Scalar_J7_189_korrektsiya_zaderzhki_uoz_pri_10240_ob_min[0]
        * (uint8_t)rpm_index;
    k = (uint8_t)(raw_advance + (uint8_t)(angle_product >> 8));
    ignition_work_bank = bank;
    ignition_work_angle_base = (uint8_t)(0x90u - k);
    ignition_work_fraction_index = fraction_index;
    ignition_work_fraction = fraction;
    ignition_work_control_zone = control_zone;
    ignition_work_retard_base = retard_base;
    ignition_build_event_records_rows();
    ignition_event_dwell[bank] = g_ignition_dwell_ticks;
    ignition_event_flags[bank] = (uint8_t)(low_zone
        | (g_launch_active != 0u ? 0x02u : 0u));
    ignition_event_switch[bank] = (uint8_t)(24u - fraction_index);
    ignition_active_record = bank;
    ignition_event_records_valid = 1u;
}
#endif

#if defined(__SDCC)
void Ignition_Process_Crank_Edge(uint16_t capture, uint16_t interval,
    uint8_t position, uint8_t r7, uint8_t phase) __naked
{
    (void)capture;
    (void)interval;
    (void)position;
    (void)r7;
    (void)phase;
    __asm
        ; Читаем параметры из штатного кадра SDCC без пролога и копий на стек.
        mov     r0,dpl
        mov     r1,dph
        mov     dptr,#_ignition_edge_capture
        mov     a,r0
        movx    @dptr,a
        inc     dptr
        mov     a,r1
        movx    @dptr,a

        mov     r0,sp
        dec     r0
        dec     r0
        mov     a,@r0
        mov     r3,a
        dec     r0
        mov     a,@r0
        mov     r2,a
        dec     r0
        mov     a,@r0
        mov     r4,a
        dec     r0
        mov     a,@r0
        mov     r5,a
        dec     r0
        mov     a,@r0
        anl     a,#0x03
        mov     r6,a

        mov     dptr,#_ignition_edge_interval
        mov     a,r2
        movx    @dptr,a
        inc     dptr
        mov     a,r3
        movx    @dptr,a
        mov     dptr,#_ignition_edge_position
        mov     a,r4
        movx    @dptr,a
        mov     dptr,#_ignition_edge_r7
        mov     a,r5
        movx    @dptr,a
        mov     dptr,#_ignition_edge_phase
        mov     a,r6
        movx    @dptr,a

        lcall   _ignition_scheduler_initialize
        jb      _ignition_event_records_valid,IGNEDGE_RECORDS_READY
        ljmp    IGNEdge_RETURN
IGNEDGE_RECORDS_READY:
        mov     dptr,#_ignition_edge_interval
        movx    a,@dptr
        mov     r2,a
        inc     dptr
        movx    a,@dptr
        orl     a,r2
        jnz     IGNEdge_INTERVAL_READY
        ljmp    IGNEdge_RETURN
IGNEdge_INTERVAL_READY:

        mov     dptr,#_ignition_edge_position
        movx    a,@dptr
        clr     c
        subb    a,#0x3C
        jc      IGNEdge_POSITION_READY
        movx    @dptr,a
IGNEdge_POSITION_READY:

        mov     dptr,#_ignition_edge_r7
        movx    a,@dptr
        mov     r7,a
        jnz     IGNEdge_COUNTER_READY
        mov     dptr,#_ignition_ram68
        movx    a,@dptr
        inc     a
        mov     r5,a
        mov     dptr,#_ignition_ram69
        movx    a,@dptr
        mov     r6,a
        mov     a,r5
        clr     c
        subb    a,r6
        jc      IGNEdge_COUNTER_STORE
        mov     r5,#0x00
IGNEdge_COUNTER_STORE:
        mov     a,r6
        clr     c
        subb    a,#0x03
        jc      IGNEdge_COUNTER_WRITE
        mov     r5,#0x01
IGNEdge_COUNTER_WRITE:
        mov     dptr,#_ignition_ram68
        mov     a,r5
        movx    @dptr,a
IGNEdge_COUNTER_READY:

        mov     dptr,#_ignition_active_record
        movx    a,@dptr
        mov     r4,a
        mov     dptr,#_ignition_event_switch
        mov     a,r4
        add     a,dpl
        mov     dpl,a
        movx    a,@dptr
        mov     r5,a
        mov     dptr,#_ignition_edge_r7
        movx    a,@dptr
        cjne    a,ar5,IGNEDGE_PHASE_READY
        mov     dptr,#_ignition_edge_phase
        movx    a,@dptr
        mov     dptr,#_ignition_phase_selector
        movx    @dptr,a
IGNEDGE_PHASE_READY:
        mov     dptr,#_ignition_edge_r7
        movx    a,@dptr
        cjne    a,#0x08,EDGE_SCHEDULE_NEAR
        sjmp    EDGE_PHASE_CONTINUE
EDGE_SCHEDULE_NEAR:
        ljmp    EDGE_SCHEDULE
EDGE_PHASE_CONTINUE:

        mov     dptr,#_ignition_edge_phase
        movx    a,@dptr
        mov     r6,a
        xrl     a,#0x02
        rl      a
        rl      a
        mov     r2,a
        mov     a,r6
        anl     a,#0x01
        jnz     IGNEdge_DEST_READY
        mov     r3,#0x04
        sjmp    IGNEdge_DEST_SET
IGNEdge_DEST_READY:
        mov     r3,#0x00
IGNEdge_DEST_SET:
        mov     dptr,#_ignition_event_records
        mov     a,r4
        swap    a
        add     a,r2
        add     a,dpl
        mov     dpl,a
        clr     a
        addc    a,dph
        mov     dph,a
        mov     r2,dpl
        mov     r4,dph
        mov     dptr,#_ignition_active_events
        mov     a,r3
        add     a,dpl
        mov     dpl,a
        clr     a
        addc    a,dph
        mov     dph,a
        mov     r0,dpl
        mov     r1,dph
        mov     r6,#0x04
IGNEDGE_COPY_EVENTS:
        mov     dpl,r2
        mov     dph,r4
        movx    a,@dptr
        mov     r5,a
        inc     dptr
        mov     r2,dpl
        mov     r4,dph
        mov     dpl,r0
        mov     dph,r1
        mov     a,r5
        movx    @dptr,a
        inc     dptr
        mov     r0,dpl
        mov     r1,dph
        djnz    r6,IGNEDGE_COPY_EVENTS

        mov     dptr,#_ignition_active_record
        movx    a,@dptr
        mov     r4,a
        mov     dptr,#_ignition_event_flags
        add     a,dpl
        mov     dpl,a
        movx    a,@dptr
        mov     dptr,#_ignition_active_flags
        movx    @dptr,a

        mov     dptr,#_ignition_active_record
        movx    a,@dptr
        rl      a
        add     a,#_ignition_event_dwell
        mov     dpl,a
        clr     a
        addc    a,#(_ignition_event_dwell >> 8)
        mov     dph,a
        movx    a,@dptr
        mov     r5,a
        inc     dptr
        movx    a,@dptr
        mov     r6,a
        mov     c,0xaf
        clr     0xaf
        mov     dptr,#_g_ignition_active_dwell_ticks
        mov     a,r5
        movx    @dptr,a
        inc     dptr
        mov     a,r6
        movx    @dptr,a
        jnc     IGNEdge_DWELL_EA_WAS_DISABLED
        setb    0xaf
IGNEdge_DWELL_EA_WAS_DISABLED:

        mov     dptr,#_ignition_active_flags
        movx    a,@dptr
        anl     a,#0x02
        jz      IGNEdge_LAUNCH_READY
        mov     dptr,#_g_ignition_launch_retard
        movx    a,@dptr
        mov     r5,a
        mov     dptr,#_ignition_active_events
        movx    a,@dptr
        add     a,r5
        cjne    a,#0x3C,IGNEDGE_LAUNCH_FIRST_CHECK
IGNEDGE_LAUNCH_FIRST_CHECK:
        jc      IGNEdge_LAUNCH_FIRST_STORE
        add     a,#0xC4
IGNEdge_LAUNCH_FIRST_STORE:
        movx    @dptr,a
        inc     dptr
        inc     dptr
        movx    a,@dptr
        add     a,r5
        cjne    a,#0x3C,IGNEDGE_LAUNCH_SECOND_CHECK
IGNEDGE_LAUNCH_SECOND_CHECK:
        jc      IGNEdge_LAUNCH_SECOND_STORE
        add     a,#0xC4
IGNEdge_LAUNCH_SECOND_STORE:
        movx    @dptr,a
IGNEdge_LAUNCH_READY:

        mov     dptr,#_g_sensor_rpm_raw
        movx    a,@dptr
        mov     dpl,a
        inc     dptr
        movx    a,@dptr
        mov     dph,a
#if OPENJ7_LIMIT_RPM_PER_COUNT == 30u
        mov     a,#0x1E
#else
        mov     a,#0x28
#endif
        push    acc
        clr     a
        push    acc
        lcall   __divuint
        dec     sp
        dec     sp
        mov     r5,dpl
        mov     dptr,#_g_launch_rpm_limit
        movx    a,@dptr
        mov     r6,a
        mov     a,r5
        clr     c
        subb    a,r6
        jnc     IGNEdge_RPM_LIMIT_ZERO
        mov     a,r6
        clr     c
        subb    a,r5
        sjmp    IGNEdge_RPM_LIMIT_STORE
IGNEdge_RPM_LIMIT_ZERO:
        clr     a
IGNEdge_RPM_LIMIT_STORE:
        mov     dptr,#_ignition_ram69
        movx    @dptr,a

EDGE_SCHEDULE:
        lcall   _ignition_schedule_active_events
IGNEdge_RETURN:
        ret
    __endasm;
}
#else
void Ignition_Process_Crank_Edge(uint16_t capture, uint16_t interval,
    uint8_t position, uint8_t r7, uint8_t phase)
{
    uint8_t bank;
    uint8_t row;
    uint8_t slot_base;
    uint8_t r6;
    uint8_t rpm_code;
    uint8_t OPENJ7_XDATA *event_source;
    uint8_t OPENJ7_XDATA *active_events;

    ignition_scheduler_initialize();
    if (ignition_event_records_valid == 0u || interval == 0u) {
        return;
    }
    phase &= 0x03u;
    r6 = position >= 60u ? (uint8_t)(position - 60u) : position;
    if (r7 == 0u) {
        ++ignition_ram68;
        if (ignition_ram68 >= ignition_ram69) {
            ignition_ram68 = 0u;
        }
        if (ignition_ram69 >= 3u) {
            ignition_ram68 = 1u;
        }
    }
    bank = ignition_active_record;
    if (r7 == ignition_event_switch[bank]) {
        ignition_phase_selector = phase;
    }
    if (r7 == 8u) {
        uint16_t current_rpm = g_sensor_rpm_raw;
        row = (uint8_t)((phase ^ 0x02u) * 4u);
        slot_base = (phase & 1u) != 0u ? 0u : 4u;
        event_source = &ignition_event_records[bank][row];
        active_events = &ignition_active_events[slot_base];
        active_events[0] = event_source[0];
        active_events[1] = event_source[1];
        active_events[2] = event_source[2];
        active_events[3] = event_source[3];
        ignition_active_flags = ignition_event_flags[bank];
        ignition_publish_active_dwell(ignition_event_dwell[bank]);
        if ((ignition_active_flags & 0x02u) != 0u) {
            uint8_t launch_offset = g_ignition_launch_retard;
            uint8_t adjusted = (uint8_t)(active_events[0] + launch_offset);
            if (adjusted >= 60u) {
                adjusted = (uint8_t)(adjusted - 60u);
            }
            active_events[0] = adjusted;
            adjusted = (uint8_t)(active_events[2] + launch_offset);
            if (adjusted >= 60u) {
                adjusted = (uint8_t)(adjusted - 60u);
            }
            active_events[2] = adjusted;
        }
        rpm_code = (uint8_t)(current_rpm / OPENJ7_LIMIT_RPM_PER_COUNT);
        ignition_ram69 = g_launch_rpm_limit > rpm_code
            ? (uint8_t)(g_launch_rpm_limit - rpm_code) : 0u;
    }
    ignition_edge_capture = capture;
    ignition_edge_interval = interval;
    ignition_edge_position = r6;
    ignition_schedule_active_events();
}
#endif

#if defined(OPENJ7_TEST_PHASE)
void Ignition_Scheduler_Reset(void)
{
    ignition_scheduler_initialized = 0u;
    ignition_scheduler_initialize();
}
#endif

#if defined(OPENJ7_TEST_PHASE)
void Ignition_Test_Build_Events(uint8_t raw_advance, uint8_t dwell_raw)
{
    g_ignition_dwell_raw_value = dwell_raw;
    g_ignition_dwell_ticks = (uint16_t)(((uint16_t)dwell_raw * 21u) / 2u);
    ignition_build_event_records(raw_advance, dwell_raw);
}
#endif
#endif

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
#if !defined(ROTARY_ENGINE)
    ignition_scheduler_initialize();
#endif

    g_ignition_raw_map_value = ignition_runtime_override_active != 0u
        ? ignition_runtime_override_raw : 0u;
    g_ignition_correction_f802 = 0u;
    g_ignition_dwell_raw_value = 0u;
    g_ignition_dwell_ticks = 0u;
    /* FNDE9E выдаёт raw byte; градусы и compare ticks здесь не определены. */
    g_ignition_advance_ticks = 0u;
    g_ignition_deadline = 0u;
#if !defined(ROTARY_ENGINE)
    HAL_Clear_Engine_Compare_Deadlines();
#endif

    if (g_overheat_cut_active != 0u) {
#if defined(ROTARY_ENGINE)
        rotary_plan_ready = 0u;
#else
        ignition_event_records_valid = 0u;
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

    if (ignition_start_override_active != 0u
            && ignition_runtime_override_active == 0u) {
#if defined(ROTARY_ENGINE)
        uint8_t raw_advance = (uint8_t)ignition_start_override_raw;
#else
        int16_t start_advance = (int16_t)ignition_start_override_raw;
        uint8_t raw_advance = start_advance > 0
            ? (uint8_t)start_advance
            : 0u;
#endif

#if !defined(ROTARY_ENGINE)
        ignition_build_event_records(raw_advance,
            g_ignition_dwell_raw_value);
#endif
        raw_advance = subtract_knock_retard(raw_advance);
        g_ignition_raw_map_value = raw_advance;
#if defined(ROTARY_ENGINE)
        prepare_rotary_ignition((int8_t)raw_advance);
#endif
        ignition_advance_rate_value = (int8_t)raw_advance;
        ignition_advance_rate_ticks = 0u;
        return;
    }

    if (ignition_inputs_valid == 0u) {
#if !defined(ROTARY_ENGINE)
        ignition_event_records_valid = 0u;
#endif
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

    if (ignition_runtime_override_active != 0u) {
        value = ignition_runtime_override_raw;
    } else if (Diagnostics_Is_DTC_Active(OPENJ7_DTC_THROTTLE_SENSOR) != 0u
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

#if defined(OPENJ7_FUNCTION_PROBE)
    /* SPEC-ign-003, D:62 на выходе DEFB до регулятора ХХ и ограничителей. */
    ignition_probe_d62 = value;
#endif
    if (idle_active != 0u
            && ignition_coolant_index <
                Map_J7_036_korrektsiya_uoz_na_khkh_COUNT) {
        uint8_t rpm_index = Calibration_Rpm_Runtime32(
            g_ignition_input_rpm_raw);
        uint8_t idle_base = (uint8_t)Map_J7_035_uoz_na_khkh[rpm_index];
        uint8_t coolant_correction = (uint8_t)
            Map_J7_036_korrektsiya_uoz_na_khkh[
                ignition_coolant_index];

        /* GET_UOZ_XX keeps the supplied UOZXX_1 base when DEV_FLAGS.2 is set. */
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

    if (g_sensor_vss_valid != 0u) {
        integral_index = Sensors_Get_VSS_Speed_Index();
        integral_index = OPENJ7_IGNITION_GEAR_INDEX(
            integral_index, Map_Ignition_Gear_Correction_COUNT);
        OPENJ7_APPLY_IGNITION_GEAR_CORRECTION(value,
            Map_Ignition_Gear_Correction[integral_index], value);
    }

    value = (uint8_t)ignition_apply_runtime_limits((int8_t)value);

#if !defined(ROTARY_ENGINE)
    ignition_build_event_records(value, g_ignition_dwell_raw_value);
#endif
    value = subtract_knock_retard(value);

    g_ignition_raw_map_value = value;
#if defined(ROTARY_ENGINE)
    prepare_rotary_ignition((int8_t)value);
#endif
}

static void ignition_publish_active_dwell(uint16_t dwell)
{
#if defined(__SDCC)
    __critical {
        g_ignition_active_dwell_ticks = dwell;
    }
#else
    uint8_t previous_ea = HAL_Interrupts_Save();

    g_ignition_active_dwell_ticks = dwell;
    HAL_Interrupts_Restore(previous_ea);
#endif
}

