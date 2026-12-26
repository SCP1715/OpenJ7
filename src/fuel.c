#include "fuel.h"

#include "calibration.h"
#include "calibration_data.h"
#include "gtc.h"
#include "cutoff.h"
#include "diagnostics.h"
#include "hal.h"
#include "idle.h"
#include "lambda.h"
#include "olt.h"
#include "sensors.h"
#include "start.h"

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_TEST_OLT) \
    && !defined(OPENJ7_TEST_EEPROM) && !defined(OPENJ7_TEST_BENCH) \
    && !defined(OPENJ7_TEST_CUTOFF) && !defined(OPENJ7_TEST_PHASE) \
    && !defined(OPENJ7_SMOKE_TEST) && !defined(OPENJ7_DEBUG)
#define OPENJ7_PRODUCTION_PRESSURE_INPUTS_SCALED
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_TEST_PHASE) \
    || defined(OPENJ7_DEBUG)
#define OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS
#endif

#if defined(OPENJ7_INJECTION_CONVENTION_SOI) \
    && defined(OPENJ7_INJECTION_CONVENTION_EOI)
#error Select only one injection-phase convention
#endif

OPENJ7_XDATA volatile uint16_t g_injector_pulse_ticks;
OPENJ7_XDATA volatile uint16_t g_injector_deadline;
OPENJ7_XDATA volatile uint16_t g_injector_final_value;
OPENJ7_XDATA volatile uint16_t g_injector_static_scaled_value;
#if defined(ROTARY_ENGINE)
static OPENJ7_XDATA uint16_t rotary_half_time;
static OPENJ7_XDATA volatile uint16_t rotary_full_ticks;
static OPENJ7_XDATA volatile uint16_t rotary_half_ticks;
static OPENJ7_XDATA volatile uint16_t rotary_takeover_min_period;
static OPENJ7_XDATA volatile uint8_t rotary_cut_channels[2];
static OPENJ7_XDATA volatile uint8_t rotary_fuel_ready;

static uint16_t rotary_injector_ticks(uint16_t time)
{
    uint16_t ticks = (uint16_t)(time + time / 3u);
    return ticks < time ? 0xFFFFu : ticks;
}

void Fuel_Rotary_Stop(void)
{
    rotary_fuel_ready = 0u;
}

static void publish_rotary_fuel(void)
{
    uint8_t rotor;
    uint16_t full = g_injector_pulse_ticks;

    rotary_fuel_ready = 0u;
    if (full == 0u) {
        return;
    }
    rotary_half_ticks = rotary_injector_ticks(rotary_half_time);
    rotary_full_ticks = full;
    /* Один впрыск на ротор за оборот. Интервал зуба целочисленный,
     * поэтому округление порога вверх даёт ровно условие duty <= 95%. */
#if TRIGGER_TOTAL_TEETH == 60u
    rotary_takeover_min_period = (uint16_t)(1u + (full - 1u) / 57u);
#else
    rotary_takeover_min_period = (uint16_t)(1u
        + ((uint32_t)full * 100u - 1u) / (95u * TRIGGER_TOTAL_TEETH));
#endif
    for (rotor = 0u; rotor < 2u; ++rotor) {
        uint8_t first = (uint8_t)(rotor << 1);
        rotary_cut_channels[rotor] = Cutoff_Is_Cylinder_Cut(first, rotor)
            | (uint8_t)((uint8_t)Cutoff_Is_Cylinder_Cut((uint8_t)(first ^ 3u), rotor) << 1);
    }
    rotary_fuel_ready = 1u;
}

void Fuel_Rotary_Capture(uint16_t tooth_period, uint8_t slot)
{
    uint8_t rotor = (uint8_t)(slot & 1u);
    uint8_t cut;
    uint8_t status;
    uint8_t first;
    uint16_t width;
    uint16_t end;

    if (!rotary_fuel_ready || tooth_period == 0u || g_overheat_cut_active) {
        return;
    }
    cut = rotary_cut_channels[rotor];
    /* DA10: младшие две пары — выходы 3/2, старшие — выходы 1/4. */
    status = g_da10_diagnostic_status[0];
    if (rotor == 0u) {
        status >>= 4;
    }
    status &= 0x0Fu;
    if (cut == 0u && (status == 0x07u || status == 0x0Du)) {
        if (tooth_period < rotary_takeover_min_period) {
            return;
        }
        width = rotary_full_ticks;
    } else {
        width = rotary_half_ticks;
    }
    if (width == 0u) {
        return;
    }

    /* Остаток времени до начала оставляет запас для записи CM0..CM3.
     * EOI держит одну точку окончания для одиночного и парного импульса. */
    end = (uint16_t)(HAL_Timer2_Get() + 128u +
#if defined(OPENJ7_INJECTION_CONVENTION_EOI)
        rotary_full_ticks);
#else
        width);
#endif
    /* CM2/CM3 управляют форсунками 1/4 первого ротора; CM0/CM1 —
     * форсунками 3/2 второго. Индекс здесь совпадает с аппаратным CM. */
    first = rotor == 0u ? 2u : 0u;
    if ((status & 3u) == 3u && (cut & 1u) == 0u) {
        HAL_Rotary_Schedule_Pulse(first, end, width);
    }
    if (status >= 0x0Cu && (cut & 2u) == 0u) {
        HAL_Rotary_Schedule_Pulse((uint8_t)(first + 1u), end, width);
    }
}
#endif
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
OPENJ7_XDATA volatile uint8_t g_injector_voltage_addition;
OPENJ7_XDATA volatile uint8_t g_injector_a071_value;
OPENJ7_XDATA uint16_t g_fuel_raw_load_value;
#endif
OPENJ7_XDATA volatile uint16_t g_fuel_combined_fill;
OPENJ7_XDATA uint16_t g_fuel_filtered_fill;
OPENJ7_XDATA uint16_t g_fuel_derived_fill;
#if defined(OPENJ7_TEST_PHASE)
OPENJ7_XDATA uint16_t g_fuel_test_base_request;
OPENJ7_XDATA uint16_t g_fuel_test_request;
OPENJ7_XDATA uint8_t g_fuel_test_paired_mode;
OPENJ7_XDATA uint8_t g_fuel_test_rpm_q4;
OPENJ7_XDATA uint8_t g_fuel_test_gbc_q4;
#endif
OPENJ7_XDATA volatile uint16_t g_fuel_hsp_additional_raw;
uint8_t g_fuel_output_byte;
#if defined(OPENJ7_FUNCTION_PROBE)
OPENJ7_XDATA uint8_t fuel_probe_ff48;
#endif

static void fuel_publish_hsp_additional_raw(uint16_t value)
{
#if defined(__SDCC)
    __critical {
        g_fuel_hsp_additional_raw = value;
    }
#else
    uint8_t previous_ea = HAL_Interrupts_Save();

    g_fuel_hsp_additional_raw = value;
    HAL_Interrupts_Restore(previous_ea);
#endif
}

#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
OPENJ7_XDATA uint8_t g_fuel_throttle_factor;
OPENJ7_XDATA uint8_t g_fuel_pressure_factor;
OPENJ7_XDATA uint8_t g_fuel_temperature_factor;
OPENJ7_XDATA uint8_t g_fuel_temperature_fraction;
/* Стендовый флаг не занимает последний битовый байт, нужный регистрам SDCC. */
OPENJ7_XDATA uint8_t g_fuel_calculation_valid;
OPENJ7_XDATA volatile uint8_t g_injection_phase_base;
OPENJ7_XDATA volatile uint8_t g_injection_phase_target;
#endif
OPENJ7_XDATA uint8_t g_fuel_temperature_state;

#include "fuel_injection_phase.inc"

#if !defined(ROTARY_ENGINE)
#if defined(__SDCC)
static void clear_injector_compare_deadlines(void) __naked
{
    __asm
        mov     dptr,#_g_injector_compare_deadlines
        mov     r7,#0x08
        clr     a
FUEL_CLEAR_INJECTOR_DEADLINES:
        movx    @dptr,a
        inc     dptr
        djnz    r7,FUEL_CLEAR_INJECTOR_DEADLINES
        ret
    __endasm;
}
#else
static void clear_injector_compare_deadlines(void)
{
    g_injector_compare_deadlines[0] = 0u;
    g_injector_compare_deadlines[1] = 0u;
    g_injector_compare_deadlines[2] = 0u;
    g_injector_compare_deadlines[3] = 0u;
}
#endif
#endif

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
static OPENJ7_BIT drt_fixed_weight_mode;
#endif

#if !defined(ROTARY_ENGINE)
static void update_injector_compare_deadlines(uint8_t slot)
{
    uint8_t channel;
    uint8_t cylinder;
    uint8_t paired;
    uint16_t deadline;
    uint16_t firing_cylinders;

    if (slot >= 4u || g_injector_pulse_ticks == 0u) {
        return;
    }
    deadline = (uint16_t)(HAL_Timer2_Get() + g_injector_pulse_ticks);

    paired = (uint8_t)(g_phase_state != OPENJ7_PHASE_SYNCED_CAM
        && g_phase_state != OPENJ7_PHASE_SYNCED_MISFIRE);
    firing_cylinders = Sensors_Map_Firing_Order_Slots(slot, paired);
    for (channel = 0u; channel < 2u; ++channel) {
        cylinder = (uint8_t)firing_cylinders;
        if (cylinder < 4u && Cutoff_Is_Cylinder_Cut(cylinder, slot) == 0u
                && Sensors_Phase_Sync_Should_Cut_Cylinder(cylinder) == 0u) {
            g_injector_compare_deadlines[cylinder] = deadline;
        }
        firing_cylinders >>= 8;
    }
}

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
static uint8_t fuel_async_compare_mask(uint8_t slot)
{
    static OPENJ7_CODE_CONST const uint8_t route_mask[8] = {
        0x02u, 0x04u, 0x01u, 0x08u, 0x03u, 0x0Cu, 0x03u, 0x0Cu
    };
    static OPENJ7_CODE_CONST const uint8_t compare_to_cylinder[4] = {
        2u, 1u, 0u, 3u
    };
    uint8_t channel;
    uint8_t mask;
    uint8_t bit = 1u;

    mask = route_mask[drt_fixed_weight_mode ? slot + 4u : slot];
    for (channel = 0u; channel < 4u; ++channel, bit <<= 1) {
        if ((mask & bit) != 0u) {
            uint8_t cylinder = compare_to_cylinder[channel];
            if (Cutoff_Is_Cylinder_Cut(cylinder, slot) != 0u
                    || Sensors_Phase_Sync_Should_Cut_Cylinder(cylinder) != 0u) {
                mask ^= bit;
            }
        }
    }
    return mask;
}
#endif
#endif
OPENJ7_XDATA volatile Fuel_Source_Inputs fuel_inputs;
OPENJ7_BIT volatile g_fuel_inputs_valid;
OPENJ7_XDATA uint8_t g_fuel_warmup_factor_q7;
OPENJ7_XDATA uint8_t g_fuel_warmup_correction_active;
OPENJ7_XDATA volatile Fuel_Injection_Inputs injector_inputs;
OPENJ7_BIT volatile g_injector_inputs_valid;
static OPENJ7_BIT start_request_active;
/* Счётчики вынесены из локального кадра: IDATA у цели ограничен. */
typedef struct {
    uint16_t fuel_film_storage;
    uint16_t fuel_film_previous_request;
    uint8_t start_request;
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    volatile uint16_t drt_accumulator;
#endif
} Fuel_Runtime_State;
static OPENJ7_XDATA Fuel_Runtime_State fuel_runtime_state;
#define start_request (fuel_runtime_state.start_request)
#define fuel_film_storage (fuel_runtime_state.fuel_film_storage)
#define fuel_film_previous_request (fuel_runtime_state.fuel_film_previous_request)
static OPENJ7_BIT fuel_film_initialized;
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
#define drt_accumulator (fuel_runtime_state.drt_accumulator)

#if defined(OPENJ7_FIXED_LAYOUT)
typedef char fuel_runtime_state_size_check[
    sizeof(Fuel_Runtime_State) == 7u ? 1 : -1];
#endif

#if !defined(__SDCC)
static void fuel_update_drt(uint8_t crank_event_slot)
{
    uint16_t addition;
    uint16_t threshold;
    uint16_t accumulator;
    if (crank_event_slot == 0xFFu
            || Sensors_CTP_Momentary_Idle_Enabled() != 0u) {
        return;
    }

    /* code_2103 публикует FF51:FF52 сразу после CALC_INJ_STAT. */
    addition = g_injector_static_scaled_value >
            Calibration_Scalar_J7_450_tsiklovaya_dobavka_vremeni_vpryska_dlya_immitatora[0]
        ? (uint16_t)(g_injector_static_scaled_value
            - Calibration_Scalar_J7_450_tsiklovaya_dobavka_vremeni_vpryska_dlya_immitatora[0])
        : 0u;

    accumulator = (uint16_t)(drt_accumulator + addition);
    drt_accumulator = accumulator;

    /* code_2295 выбрасывает остаток при RAM_2A.0=1; иначе берёт ID 451. */
    threshold = drt_fixed_weight_mode != 0u
        ? 0x0650u
        : Calibration_Scalar_J7_451_ves_1_impulsa_drt_v_edenitsakh_vremeni_vpryska[0];
    if (accumulator < threshold) {
        return;
    }

    accumulator = (uint16_t)(accumulator - threshold);
    drt_accumulator = accumulator;
    HAL_DRT_Output_Pulse((uint8_t)(accumulator >> 8));
}
#else
static void fuel_update_drt(uint8_t crank_event_slot) __naked
{
    (void)crank_event_slot;
    /* DPL несёт слот события; адрес флага согласован с выбранной линковкой. */
    __asm
        mov a,dpl
        cjne a,#0xff,001$
        ret
001$:
#if defined(OPENJ7_FIXED_LAYOUT)
        mov dptr,#0x5f00
#else
        mov dptr,#0xffcb
#endif
        clr a
        movc a,@a+dptr
        jb acc.0,099$

        mov dptr,#_g_injector_static_scaled_value
        movx a,@dptr
        mov r0,a
        inc dptr
        movx a,@dptr
        mov r1,a
        mov dptr,#_Calibration_Scalar_J7_450_tsiklovaya_dobavka_vremeni_vpryska_dlya_immitatora
        clr a
        movc a,@a+dptr
        mov r2,a
        clr c
        mov a,r0
        subb a,r2
        mov r0,a
        mov a,r1
        subb a,#0
        mov r1,a
        jnc 002$
        mov r0,#0
        mov r1,#0
002$:
        mov dptr,#_fuel_runtime_state+5
        movx a,@dptr
        add a,r0
        mov r2,a
        inc dptr
        movx a,@dptr
        addc a,r1
        mov r3,a
        mov dptr,#_fuel_runtime_state+5
        mov a,r2
        movx @dptr,a
        inc dptr
        mov a,r3
        movx @dptr,a

        jnb _drt_fixed_weight_mode,003$
        mov r4,#0x50
        mov r5,#0x06
        sjmp 004$
003$:
        mov dptr,#_Calibration_Scalar_J7_451_ves_1_impulsa_drt_v_edenitsakh_vremeni_vpryska
        clr a
        movc a,@a+dptr
        mov r4,a
        inc dptr
        clr a
        movc a,@a+dptr
        mov r5,a
004$:
        clr c
        mov a,r2
        subb a,r4
        mov a,r3
        subb a,r5
        jc 099$
        mov a,r2
        clr c
        subb a,r4
        mov r2,a
        mov a,r3
        subb a,r5
        mov r3,a
        mov dptr,#_fuel_runtime_state+5
        mov a,r2
        movx @dptr,a
        inc dptr
        mov a,r3
        movx @dptr,a
        mov dpl,r3
        ljmp _HAL_DRT_Output_Pulse
099$:
        ret
    __endasm;
}
#endif
#endif

#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT) \
    && !defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS) \
    && !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
void Fuel_Init(void) __naked
{
    __asm
        mov     dptr,#_fuel_runtime_state
        clr     a
        movx    @dptr,a
        inc     dptr
        movx    @dptr,a
        inc     dptr
        movx    @dptr,a
        inc     dptr
        movx    @dptr,a
        inc     dptr
        movx    @dptr,a
        inc     dptr
        movx    @dptr,a
        inc     dptr
        movx    @dptr,a
        clr     _fuel_film_initialized
        clr     _drt_fixed_weight_mode
        ret
    __endasm;
}
#else
void Fuel_Init(void)
{
    fuel_film_storage = 0u;
    fuel_film_previous_request = 0u;
    fuel_film_initialized = 0u;
#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    drt_fixed_weight_mode = 0u;
    drt_accumulator = 0u;
#endif
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_injection_phase_base = 0u;
    g_injection_phase_target = 0u;
#endif
}
#endif

static uint8_t fuel_saturate_u8(uint16_t value)
{
    return (uint8_t)(value >> 8) != 0u ? 0xFFu : (uint8_t)value;
}

static uint16_t fuel_add_sat(uint16_t a, uint16_t b)
{
    uint16_t sum = (uint16_t)(a + b);
    return sum < a ? 0xFFFFu : sum;
}

static uint16_t fuel_q7(uint16_t value, uint8_t factor, uint8_t bias)
{
    uint16_t whole = Calibration_Multiply_U16_Q8(value, factor);
    uint8_t fraction = (uint8_t)(value * factor);
    if (whole >= 0x8000u) {
        return 0xFFFFu;
    }
    return fuel_add_sat((uint16_t)(whole << 1),
        (uint16_t)(((uint16_t)fraction + bias) >> 7));
}

static uint16_t apply_fuel_film(uint16_t request, uint8_t temperature_index)
{
    uint8_t deposit_coefficient;
    uint8_t release_coefficient;
    uint16_t deposit;
    uint16_t release;
    uint16_t increase;
    uint16_t film;

    if (temperature_index >= Map_J7_114_koeffitsient_plenki_po_temperature_COUNT) {
        temperature_index = Map_J7_114_koeffitsient_plenki_po_temperature_COUNT - 1u;
    }

    if (fuel_film_initialized == 0u) {
        fuel_film_initialized = 1u;
        fuel_film_previous_request = request;
        return request;
    }

    deposit_coefficient = Map_J7_114_koeffitsient_plenki_po_temperature[
        temperature_index];
    release_coefficient = Calibration_Read_Curve(
        Map_J7_115_koeffitsient_plenki_po_temperature_2, temperature_index);
    increase = request > fuel_film_previous_request
        ? (uint16_t)(request - fuel_film_previous_request)
        : 0u;
    /* Обе карты применяются как Q8-множители: берётся старший байт произведения. */
    deposit = Calibration_Multiply_U16_Q8(increase, deposit_coefficient);
    film = fuel_film_storage;
    release = Calibration_Multiply_U16_Q8(film, release_coefficient);

    film = fuel_add_sat(film - release, deposit);
    fuel_film_storage = film;
    fuel_film_previous_request = request;

    /* deposit <= increase <= request, release <= film. */
    return fuel_add_sat(request - deposit, release);
}

#include "fuel_injector_pulse.inc"

#if defined(OPENJ7_TEST_PHASE)
void Fuel_Test_Calculate_Injector_Pulse(void)
{
    injector_inputs.request_before_static_scale = g_fuel_test_request;
    injector_inputs.rpm_q4 = g_fuel_test_rpm_q4;
    injector_inputs.gbc_q4 = g_fuel_test_gbc_q4;
    injector_inputs.voltage_q4 = 0x80u;
    injector_inputs.paired_mode = g_fuel_test_paired_mode;
    injector_inputs.injector_disabled = 0u;
    g_injector_inputs_valid = 1u;
    Idle_Set_Mode_Active(0u);
    (void)calculate_injector_pulse();
}
#endif

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG) && !defined(ROTARY_ENGINE)
static uint16_t fuel_calculate_async_injection_ticks(void)
{
    uint16_t request = (uint16_t)(g_gtc_throttle_enrichment
        + g_gtc_pressure_addition);
    uint16_t scaled_request;

    if (request == 0u) {
        return 0u;
    }
    if (drt_fixed_weight_mode != 0u) {
        request >>= 1;
    }

    /* code_232E applies RAM_6F before CALC_INJ_STAT; bit 7 selects the
     * additive or subtractive Q8 correction around the neutral value. */
    scaled_request = fuel_apply_injector_correction(
        request, Lambda_Get_Async_Injection_Factor());

    scaled_request = (uint16_t)(fuel_apply_static_injector_scale(
        scaled_request) + fuel_voltage_addition);
    if (scaled_request > 0xBFFFu) {
        scaled_request = 0xBFFFu;
    }

    /* ASM computes floor(16*P/12), then keeps the low 16 bits. */
    return (uint16_t)(scaled_request + scaled_request / 3u);
}

static void fuel_update_async_injection(uint8_t slot)
{
    uint8_t mask;

    /* code_22EF проверяет порог RPM, а 0xA558 выбирает каналы Compare. */
    if (slot >= 4u || (Sensors_Get_Options_6052() & 0x40u) == 0u
            || fuel_inputs.rpm >
                Calibration_Scalar_J7_273_oboroty_otklyucheniya_kontrolya_detonatsii[0]) {
        return;
    }
    mask = fuel_async_compare_mask(slot);
    if (mask != 0u) {
        HAL_Request_Async_Injection(mask, fuel_calculate_async_injection_ticks());
    }
}

#endif

static uint16_t saturating_double(uint16_t value)
{
    if ((value & 0x8000u) != 0u) {
        return 0xFFFFu;
    }
    return (uint16_t)(value << 1);
}

#if defined(OPENJ7_LARGE_PCN_MAPS)
static uint8_t sample_throttle_factor(uint8_t options, uint8_t mode,
    uint8_t speed_q4, uint8_t throttle_q4,
    uint8_t OPENJ7_IDATA *value)
{
    if ((options & 0x08u) != 0u) {
        return Calibration_Map32x16_Sample(Map_PCN_Throttle_32x16,
            speed_q4, throttle_q4, value);
    }
    if (mode == 4u) {
        return 0u;
    }
    return Calibration_Map16_Sample(Map_PCN_Throttle_16x16,
        speed_q4, throttle_q4, value);
}

static uint8_t sample_pressure_factor(uint8_t options, uint8_t mode,
    uint8_t speed_q4, uint8_t pressure_q4,
    uint8_t OPENJ7_IDATA *value)
{
    if ((options & 0x10u) != 0u) {
        return Calibration_Map32x32_Sample(Map_PCN_Pressure_32x32,
            speed_q4, pressure_q4, value);
    }
    if (mode == 0x13u) {
        return 0u;
    }
    return Calibration_Map16_Sample(Map_PCN_Pressure_16x16,
        speed_q4, pressure_q4, value);
}
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG) \
    || (!defined(__SDCC) && !defined(__C51__))
static void fuel_copy_input_bytes(
    const volatile OPENJ7_XDATA uint8_t *source,
    volatile OPENJ7_XDATA uint8_t *destination, uint8_t count)
{
    uint8_t index;

    for (index = 0u; index < count; ++index) {
        destination[index] = source[index];
    }
}

void Fuel_Set_Source_Inputs(
    const volatile OPENJ7_XDATA Fuel_Source_Inputs *inputs)
{
    if (inputs == 0) {
        g_fuel_inputs_valid = 0u;
        return;
    }
    fuel_copy_input_bytes(
        (const volatile OPENJ7_XDATA uint8_t *)inputs,
        (volatile OPENJ7_XDATA uint8_t *)&fuel_inputs,
        sizeof(*inputs));
    g_fuel_inputs_valid = 1u;
}

void Fuel_Set_Injection_Inputs(
    const volatile OPENJ7_XDATA Fuel_Injection_Inputs *inputs)
{
    if (inputs == 0) {
        g_injector_inputs_valid = 0u;
        return;
    }
    fuel_copy_input_bytes(
        (const volatile OPENJ7_XDATA uint8_t *)inputs,
        (volatile OPENJ7_XDATA uint8_t *)&injector_inputs,
        sizeof(*inputs));
    g_injector_inputs_valid = 1u;
}
#endif

void Fuel_Set_Start_Request(uint8_t request)
{
    start_request = request;
    start_request_active = Start_Is_Cranking();
}

void Fuel_Calculate(void)
{
    uint8_t throttle_q4;
    uint8_t temperature_selector;
    uint8_t temperature_fraction;
    uint8_t temperature_remainder;
    uint8_t temperature_index;
    uint8_t temperature_target;
    uint8_t pressure_coordinate;
    uint8_t throttle_factor;
    uint8_t pressure_factor;
    uint8_t coolant_factor;
    uint8_t additive = 0u;
    uint8_t bcn_base;
    uint8_t maf_selected;
    uint8_t dad_fill;
    uint8_t bcn_temperature_factor;
    uint8_t crank_event_slot;
    uint8_t valid;
    uint8_t maf_fault;
    uint8_t throttle_fault;
    uint16_t pressure_base;
    uint16_t pressure_volume;
    uint16_t bcn_value;
    uint16_t emergency_airflow;
    uint16_t combined;
    uint16_t pressure_dynamic_addition;
    uint16_t dynamic_additions;
    uint16_t previous_fill;
    uint16_t crank_interval;
    uint16_t derived;
    uint16_t gtc_air_coolant_product;
    uint16_t injector_request;
    uint8_t gtc_surface_q7;
    uint8_t gtc_air_coolant_q7;
    uint8_t poststart_addition;
    int16_t difference;
    int16_t step;

    /* Сохраняем сырые входы для software bench/OLT. До подтверждения
     * coordinate transforms не подставляем их в Q4-поля модели. */
    g_injector_pulse_ticks = 0u;
    g_injector_deadline = 0u;
    g_injector_final_value = 0u;
    g_injector_static_scaled_value = 0u;
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_injector_voltage_addition = 0u;
    g_injector_a071_value = 0u;
    g_fuel_raw_load_value = 0u;
#endif
    g_fuel_filtered_fill = 0u;
    g_fuel_derived_fill = 0u;
#if defined(OPENJ7_TEST_PHASE)
    g_fuel_test_base_request = 0u;
#endif
    fuel_publish_hsp_additional_raw(0u);
    g_fuel_output_byte = 0u;
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_fuel_throttle_factor = 0u;
    g_fuel_pressure_factor = 0u;
    g_fuel_temperature_factor = 0u;
    g_fuel_temperature_fraction = 0u;
#endif
    g_fuel_temperature_state = 0u;
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_fuel_calculation_valid = 0u;
#endif
#if !defined(ROTARY_ENGINE)
    clear_injector_compare_deadlines();
#endif
    crank_event_slot = Sensors_Take_Crank_Fuel_Event();

    if (Cutoff_Requires_Global_Injector_Cut() != 0u) {
        goto fuel_calculation_invalid;
    }

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    if (calculate_injector_pulse() == 0u) {
        g_injector_pulse_ticks = 0u;
        g_injector_deadline = 0u;
    }
#endif

    if (g_fuel_inputs_valid == 0u) {
        goto fuel_calculation_invalid;
    }

    maf_fault = Diagnostics_Is_DTC_Active(OPENJ7_DTC_MAF_SENSOR);
    throttle_fault = Diagnostics_Is_DTC_Active(
        OPENJ7_DTC_THROTTLE_SENSOR);
    maf_selected = (uint8_t)((fuel_inputs.options_5f02 & 0x01u) == 0u
        && g_sensor_maf_fuel_load_valid != 0u
        && maf_fault == 0u);
    /* code_1666: Options.0 выбирает альтернативу ДМРВ, бит 1 — таблицу. */
    dad_fill = (fuel_inputs.options_5f02 & 3u) == 1u && !throttle_fault;
    emergency_airflow = 0u;
    if (maf_selected == 0u
            && (fuel_inputs.options_5f02 & 0x01u) == 0u
            && maf_fault != 0u && throttle_fault != 0u) {
        /* code_18A5: при одновременном отказе ДМРВ/ДПДЗ формируется F808
         * как ID 497 × температурная коррекция 63AC / 64. Значение 2
         * отличает этот источник от обычного ДМРВ для downstream-ветвей. */
        maf_selected = 2u;
    }
    if ((fuel_inputs.options_5f02 & 0x01u) == 0u
            && maf_selected == 0u
            && maf_fault == 0u) {
        goto fuel_calculation_invalid;
    }

    /* MOD00_FNE2A5: Tz surface selection and signed Q8 temperature state. */
#if defined(OPENJ7_PRODUCTION_PRESSURE_INPUTS_SCALED)
    /* Production передаёт throttle_raw только из уже ограниченного 0..100. */
    throttle_q4 = Map_Throttle_Quantizer_101[fuel_inputs.throttle_raw];
#else
    valid = Calibration_Throttle_Quantize(fuel_inputs.throttle_raw,
        &throttle_q4);
    if (valid == 0u) {
        goto fuel_calculation_invalid;
    }
#endif
    pressure_coordinate = fuel_inputs.pressure_coordinate;
    if ((fuel_inputs.options_5f02 & 0x40u) != 0u) {
        valid = Calibration_Map16_Sample(
            Calibration_Fuel_Temp_Pressure_Select,
            fuel_inputs.runtime_speed_q4, fuel_inputs.pressure_coordinate,
            &temperature_selector);
    } else {
        valid = Calibration_Map16_Sample(
            Calibration_Fuel_Temp_Throttle_Select,
            fuel_inputs.runtime_speed_q4, throttle_q4,
            &temperature_selector);
    }
    if (valid == 0u) {
        goto fuel_calculation_invalid;
    }

    temperature_target = Calibration_Blend_Q8(fuel_inputs.air_temp_current,
        fuel_inputs.air_temp_target, temperature_selector);
    temperature_target = Calibration_Blend_Q8(
        fuel_inputs.air_temp_previous_filter, temperature_target,
        fuel_inputs.temp_filter_q8);
    g_fuel_temperature_state = temperature_target;
    temperature_index = (uint8_t)(temperature_target / 5u);
    if (temperature_index > 0x24u) {
        temperature_index = 0x24u;
    }
    temperature_remainder = (uint8_t)(temperature_target % 5u);
    temperature_fraction = (uint8_t)(temperature_remainder * 0x33u);
    if (Calibration_Linear_Sample(
            Calibration_Fuel_Coolant_Charge_Correction,
            OPENJ7_TEMPERATURE_POINT_COUNT,
            temperature_index, temperature_fraction,
            &temperature_fraction) == 0u) {
        goto fuel_calculation_invalid;
    }

    pressure_coordinate = fuel_inputs.pressure_coordinate;
#if defined(OPENJ7_PRODUCTION_PRESSURE_INPUTS_SCALED)
    pressure_base = (uint16_t)(((uint16_t)
        fuel_inputs.pressure_base_high << 8)
        | fuel_inputs.pressure_base_low);
#else
    if (fuel_inputs.pressure_base_is_scaled != 0u) {
        pressure_base = (uint16_t)(((uint16_t)
            fuel_inputs.pressure_base_high << 8)
            | fuel_inputs.pressure_base_low);
    } else {
        pressure_base = (uint16_t)(((uint32_t)(
            ((uint16_t)fuel_inputs.pressure_base_high << 8)
            | fuel_inputs.pressure_base_low) * (uint32_t)Calibration_Scalar_J7_349_tsilindrovyy_obem_dvigatelya[0]) >> 16);
    }
#endif

    if (maf_selected == 2u) {
        bcn_base = 0u;
    } else if (maf_selected != 0u) {
        bcn_base = g_sensor_maf_fuel_load > 0x1FE0u
            ? 0xFFu : (uint8_t)(g_sensor_maf_fuel_load >> 5);
    } else if (throttle_fault != 0u) {
        /* ASM code_3026 подменяет базовую поверхность при fault-gate;
         * GBC RT поступает от уже работающего квантователя GTC.
         * TODO: Stage 4 — сопоставить второй RAM-флаг и проверить шкалу GBC RT. */
        valid = Calibration_Map16_Sample(
            Map_J7_493_popravka_tsh_pri_avarii_dpdz,
            fuel_inputs.runtime_speed_q4, g_gtc_gbc_coordinate,
            &bcn_base);
    } else if ((fuel_inputs.options_5f02 & 0x20u) != 0u) {
        valid = Calibration_Map16_Sample(Map_BCN_Pressure_16x16,
            fuel_inputs.runtime_speed_q4, pressure_coordinate,
            &bcn_base);
    } else {
        valid = Calibration_Map16_Sample(Map_BCN_Throttle_16x16,
            fuel_inputs.runtime_speed_q4, throttle_q4, &bcn_base);
    }
    if (valid == 0u
        || (maf_selected == 0u
            && Calibration_Map16_Sample(Map_Additive_Throttle_16x16,
                fuel_inputs.psm_q4, throttle_q4, &additive) == 0u)
        || Calibration_Linear_Sample(Map_Fuel_Temperature_Coolant_39,
            Map_Fuel_Temperature_Coolant_39_COUNT,
            fuel_inputs.coolant_curve_index,
            fuel_inputs.coolant_curve_fraction,
            &bcn_temperature_factor) == 0u) {
        goto fuel_calculation_invalid;
    }
    if (maf_selected == 2u) {
        emergency_airflow = (uint16_t)(
            (uint16_t)Calibration_Scalar_J7_497_gb_pri_odnovremennom_otkaze_dmrv_i_dpdz[0]
            * Map_Fuel_Temperature_Coolant_39[
                fuel_inputs.coolant_curve_index]) >> 6;
        /* ASM насыщает, когда старший байт после сдвига /64 выходит за 1;
         * иначе публикует 16-битный результат, сдвинутый ещё на один бит. */
        bcn_base = emergency_airflow > 0x01FFu
            ? 0xFFu : (uint8_t)(emergency_airflow >> 1);
    }
    (void)Gtc_Update_Throttle_Enrichment(fuel_inputs.throttle_raw, bcn_base,
        fuel_inputs.coolant_curve_index, fuel_inputs.rpm);
    if (maf_selected == 2u) {
        bcn_value = emergency_airflow;
    } else {
        bcn_value = maf_selected != 0u
            ? g_sensor_maf_fuel_load
            : (uint16_t)(((uint16_t)bcn_base << 5)
                + ((uint16_t)additive << 3));
    }
    /* SPEC-load-017, шаг 7. В production объём уже учтён датчиком. */
    pressure_volume = dad_fill ? saturating_double(pressure_base)
        : Calibration_Multiply_U16_Q8(bcn_value, bcn_temperature_factor);
    pressure_volume = Calibration_Multiply_U16_Q8(pressure_volume,
        temperature_fraction);
    if (maf_selected != 2u
            && maf_fault != 0u
            && g_idle_mode_active != 0u) {
        uint8_t idle_correction =
            Map_J7_496_korrektsiya_avariynogo_tsh_na_khkh[
                fuel_inputs.coolant_curve_index];

        pressure_volume = Calibration_Multiply_U16_Q8(pressure_volume,
            idle_correction);
    }

#if defined(OPENJ7_LARGE_PCN_MAPS)
    if (sample_throttle_factor(fuel_inputs.options_5f02,
            fuel_inputs.capture_mode, fuel_inputs.runtime_speed_q4,
            throttle_q4, &throttle_factor) == 0u) {
#else
    if (Calibration_Map16_Sample(Map_PCN_Throttle_16x16,
            fuel_inputs.runtime_speed_q4, throttle_q4,
            &throttle_factor) == 0u) {
#endif
        goto fuel_calculation_invalid;
    }
    if (maf_selected != 0u) {
        pressure_factor = 0x80u;
#if defined(OPENJ7_LARGE_PCN_MAPS)
    } else if (sample_pressure_factor(fuel_inputs.options_5f02,
            fuel_inputs.capture_mode, fuel_inputs.runtime_speed_q4,
            pressure_coordinate, &pressure_factor) == 0u) {
#else
    } else if (Calibration_Map16_Sample(Map_PCN_Pressure_16x16,
            fuel_inputs.runtime_speed_q4, pressure_coordinate,
            &pressure_factor) == 0u) {
#endif
        goto fuel_calculation_invalid;
    }
    if (Calibration_Linear_Sample(Calibration_Fuel_Coolant_Correction,
            OPENJ7_TEMPERATURE_POINT_COUNT,
            fuel_inputs.coolant_curve_index,
            fuel_inputs.coolant_curve_fraction, &coolant_factor) == 0u) {
        goto fuel_calculation_invalid;
    }

    /* Сохранён исходный порядок: ×2 sat, PCN-ДПДЗ, ×2 sat, PCN-ДАД, ТОЖ, +4×add. */
    pressure_volume = saturating_double(pressure_volume);
    pressure_volume = Calibration_Multiply_U16_Q8(pressure_volume,
        throttle_factor);
    pressure_volume = saturating_double(pressure_volume);
    pressure_volume = Calibration_Multiply_U16_Q8(pressure_volume,
        pressure_factor);
    combined = Calibration_Multiply_U16_Q8(pressure_volume, coolant_factor);
    if (dad_fill) {
        /* CALC_DAD_GBC прибавляет 4*add после коррекции по ТОЖ. */
        combined += (uint16_t)additive << 2;
    }
    pressure_dynamic_addition = maf_selected != 0u ? 0u
        : Gtc_Update_Pressure_State(pressure_base,
            fuel_inputs.coolant_curve_index,
            fuel_inputs.rpm_runtime32, pressure_coordinate,
            (uint8_t)(fuel_inputs.options_5f02 & 0x01u));
    dynamic_additions = fuel_add_sat(pressure_dynamic_addition,
        g_gtc_throttle_enrichment);
    fuel_publish_hsp_additional_raw(dynamic_additions);
    dynamic_additions = fuel_add_sat(dynamic_additions, g_gtc_idle_exit_addition);
    combined = fuel_add_sat(combined, dynamic_additions);
    Fuel_Publish_Combined_Fill(combined);
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_fuel_throttle_factor = throttle_factor;
    g_fuel_pressure_factor = pressure_factor;
    g_fuel_temperature_factor = coolant_factor;
    g_fuel_temperature_fraction = temperature_fraction;
#endif

    /* Сглаживание MOD00_FNE2A5: signed Q8 delta и wrap результата в 16 бит. */
    previous_fill = (uint16_t)(((uint16_t)fuel_inputs.previous_fill_high << 8)
        | fuel_inputs.previous_fill_low);
    difference = (int16_t)(uint16_t)(combined - previous_fill);
    step = Calibration_Signed_Q8_Step(difference,
        fuel_inputs.idle_filter_selected != 0u
            ? fuel_inputs.idle_fill_filter_q8
            : fuel_inputs.normal_fill_filter_q8);
    g_fuel_filtered_fill = (uint16_t)(previous_fill + step);

    /* MOD00_FNE2A5: MDU computes (1000 * filtered fill) / scale. */
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_fuel_raw_load_value = g_fuel_filtered_fill;
#endif
    if (fuel_inputs.rpm != 0u) {
#if defined(OPENJ7_PRODUCTION_PRESSURE_INPUTS_SCALED)
        /* Держим атомарное чтение CC3 рядом с делением, как в MOD00_FNE2A5. */
        crank_interval = Sensors_Get_DPKV_Interval();
#else
        crank_interval = fuel_inputs.crank_interval;
#endif
        if (crank_interval == 0u) {
            /* Результат MDU при нулевом делителе не определён контрактом. */
            return;
        }
        derived = Calibration_MulDiv_U16(g_fuel_filtered_fill,
            1000u, crank_interval);
    } else {
        derived = 0u;
    }
    g_fuel_derived_fill = derived;
#if defined(OPENJ7_FUNCTION_PROBE)
    if ((((uint8_t)(derived >> 8)) & 0xFEu) != 0u) {
        g_fuel_output_byte = 0xFFu;
    } else {
        g_fuel_output_byte = (uint8_t)(derived >> 1);
    }
    /* FF48 на выходе E49A до последующих коррекций запроса. */
    fuel_probe_ff48 = g_fuel_output_byte;
#endif
    /* F82E — вход 16-битного тракта впрыска. FF48 — отдельный
     * нормализованный byte-выход MOD00 и не заменяет это наполнение. */
    injector_request = g_fuel_filtered_fill;
    if (start_request_active == 0u) {
        injector_request = Lambda_Apply_Fuel_Correction_U16(
            injector_request);
    }
    if (g_fuel_warmup_correction_active != 0u) {
        injector_request = fuel_q7(injector_request,
            g_fuel_warmup_factor_q7, 64u);
    }
    /* MOD06 добавляет масштабированную пару к базовой длительности; нулевой
     * F89D поэтому не должен обнулять базовую подачу топлива. */
    gtc_surface_q7 = g_gtc_surface_current_output;
    injector_request = fuel_add_sat(injector_request,
        fuel_q7(injector_request, gtc_surface_q7, 0u));

    /* F808:F809 соответствуют g_sensor_maf_fuel_load; derived — поздняя
     * нормализация MOD00, поэтому их значения не тождественны. */
    /* code_19BF квантует F82E, а не нормализованное F808. В обычном режиме
     * это отфильтрованное наполнение; при отказе ДМРВ — расчёт по карте 495. */
    /* Таблица 0x6BC8 обновляет состояние GBC/плёнки, а не базовый импульс. */
    (void)Gtc_Update_GBC_State(
        fuel_inputs.maf_fallback_fill_valid != 0u
            ? (uint16_t)(((uint16_t)fuel_inputs.maf_fallback_fill_high << 8)
                | fuel_inputs.maf_fallback_fill_low)
            : g_fuel_filtered_fill);
    injector_inputs.gbc_q4 = g_gtc_gbc_coordinate;
    if (g_fuel_cut_active == 0u && g_overrev_cut_active == 0u) {
        poststart_addition = Start_Get_Poststart_Fuel_Addition(
            g_gtc_gbc_coordinate);
        if (poststart_addition != 0u) {
            /* Карта размечена как процент; учёт выполняется на четырёх
             * переходах фазы после старта, как F8B1 gate в MOD05. */
            injector_request = Calibration_MulDiv_U16(injector_request,
                100u + poststart_addition, 100u);
        }
    }
    gtc_air_coolant_q7 = Gtc_Update_Fuel_Air_Coolant_Correction(
        fuel_inputs.runtime_speed_q4, g_gtc_gbc_coordinate, throttle_q4,
        fuel_inputs.coolant_curve_index,
        fuel_inputs.air_temperature_index,
        fuel_inputs.air_temperature_valid);
    gtc_air_coolant_product = fuel_q7(injector_request,
        gtc_air_coolant_q7, 64u);
    injector_request = gtc_air_coolant_product;

    /* В ASM состояние GBC и таблица идут перед downstream-ветвью плёнки
     * (code_19BF..code_1A3F); сохраняем этот порядок этапов. */
    if (g_fuel_cut_active == 0u && g_overrev_cut_active == 0u
            && Gtc_Film_Calculation_Blocked() == 0u) {
        injector_request = apply_fuel_film(injector_request,
            fuel_inputs.coolant_curve_index);
    }
    /* В IE0_0 пусковой путь подменяет R0:R1 перед общей CALC_INJ_STAT.
     * Результат обычных коррекций выше остаётся состоянием GTC, но не
     * масштабирует пусковой запрос второй раз. */
    if (start_request_active != 0u) {
        injector_request = start_request;
    }
#if defined(OPENJ7_TEST_PHASE)
    g_fuel_test_base_request = injector_request;
#endif
    g_fuel_output_byte = fuel_saturate_u8((uint16_t)(injector_request >> 1));
#if defined(OPENJ7_FUEL_DIAGNOSTIC_OUTPUTS)
    g_fuel_calculation_valid = 1u;
#endif

#if !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG)
    injector_inputs.request_before_static_scale = injector_request;
#if !defined(ROTARY_ENGINE)
    if (calculate_injector_pulse() != 0u) {
        fuel_update_async_injection(crank_event_slot);
    }
#else
    (void)calculate_injector_pulse();
#endif
    fuel_update_drt(crank_event_slot);
#endif

#if !defined(ROTARY_ENGINE)
    update_injector_compare_deadlines(crank_event_slot);
#endif
    return;

fuel_calculation_invalid:
    Fuel_Publish_Combined_Fill(0u);
}

void Fuel_Publish_Combined_Fill(uint16_t value)
{
#if defined(__SDCC)
    __critical {
        g_fuel_combined_fill = value;
    }
#else
    uint8_t previous_ea = HAL_Interrupts_Save();

    g_fuel_combined_fill = value;
    HAL_Interrupts_Restore(previous_ea);
#endif
}

#include "fuel_injector_static_scale.inc"
