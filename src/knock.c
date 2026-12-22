#include "knock.h"

#include "calibration.h"
#include "calibration_data.h"
#include "hal.h"
#include "sensors.h"
#include "sensors_config.h"

#if defined(__SDCC)
__sfr __at (0xA8) KNOCK_IEN0;
__sbit __at (0x90) KNOCK_HIP_MOSI;
__sbit __at (0x91) KNOCK_HIP_SCK;
__sbit __at (0x95) KNOCK_HIP_ENABLE;
__sbit __at (0x97) KNOCK_HIP_CS;
#elif defined(__C51__)
#include <reg51.h>
sfr KNOCK_IEN0 = 0xA8;
sbit KNOCK_HIP_MOSI = P1 ^ 0;
sbit KNOCK_HIP_SCK = P1 ^ 1;
sbit KNOCK_HIP_ENABLE = P1 ^ 5;
sbit KNOCK_HIP_CS = P1 ^ 7;
#endif

#define KNOCK_EVENT_MASK 0x0Fu
#define KNOCK_EA_MASK 0x80u
#define KNOCK_LEARNING_ZONES 12u
#define KNOCK_LEARNING_CELLS (OPENJ7_KNOCK_CHANNEL_COUNT * KNOCK_LEARNING_ZONES)
#define KNOCK_NOISE_ERROR_LIMIT \
    Calibration_Scalar_J7_180_ogranichenie_smescheniya_uoz_pri_oshibkakh_urovnya_shuma[0]

OPENJ7_XDATA volatile uint8_t g_knock_event_mask;
OPENJ7_XDATA volatile uint8_t g_knock_event;
OPENJ7_XDATA volatile uint8_t g_knock_retard[OPENJ7_KNOCK_CHANNEL_COUNT];
OPENJ7_XDATA volatile uint16_t g_knock_noise_accumulator;
OPENJ7_XDATA volatile uint8_t g_knock_rpm_1;
OPENJ7_XDATA volatile uint8_t g_knock_zone_number;
OPENJ7_XDATA uint8_t g_knock_learning_table[KNOCK_LEARNING_CELLS];
OPENJ7_BIT volatile g_knock_learning_dirty;

#if defined(__SDCC) && defined(OPENJ7_FIXED_LAYOUT)
/* Освобождённый байт 428 хранит RET для короткого runtime-вызова. */
__code __at (0x5FE6) const uint8_t Knock_Return_Trampoline = 0x22u;
#endif

static OPENJ7_XDATA uint8_t knock_rpm_index;
static OPENJ7_XDATA uint8_t knock_rpm_runtime;
static OPENJ7_XDATA uint8_t knock_rpm_runtime32;
static OPENJ7_XDATA uint8_t knock_gbc_coordinate;
static OPENJ7_XDATA uint8_t knock_pressure_mode;
static OPENJ7_BIT volatile knock_update_pending;
static OPENJ7_XDATA uint8_t knock_recovery_count[OPENJ7_KNOCK_CHANNEL_COUNT];
static OPENJ7_XDATA uint8_t knock_min_cycle_count[OPENJ7_KNOCK_CHANNEL_COUNT];
static OPENJ7_XDATA uint16_t knock_cylinder_noise[OPENJ7_KNOCK_CHANNEL_COUNT];
static OPENJ7_XDATA uint8_t knock_sensor_error_count;
OPENJ7_XDATA uint8_t g_knock_sensor_error;
OPENJ7_XDATA volatile uint8_t g_state_2b5;
/* Секции не вкладываются; общий байт хранит прежнее EA без передачи его через ABI. */
#if defined(OPENJ7_ENABLE_TEST_API)
static OPENJ7_XDATA volatile uint8_t knock_saved_interrupts_enabled;
#endif
static OPENJ7_XDATA uint8_t knock_sample_raw;
static OPENJ7_BIT knock_sample_valid;
static OPENJ7_BIT knock_control_zone_active;
static OPENJ7_BIT knock_training_allowed;
static OPENJ7_BIT knock_noise_calibration_zone_active;
static OPENJ7_XDATA uint8_t knock_adc_baseline;
static OPENJ7_BIT knock_noise_diagnostic_active;
OPENJ7_BIT g_knock_noise_low_error;
OPENJ7_BIT g_knock_noise_high_error;
static OPENJ7_XDATA uint16_t knock_noise_product;
static OPENJ7_XDATA uint16_t knock_sample_threshold;
static OPENJ7_XDATA uint8_t knock_relative_threshold;
static uint8_t knock_integrator_time;
static OPENJ7_BIT knock_runtime_state_valid;
static OPENJ7_XDATA uint8_t knock_window_start_initial;
static OPENJ7_XDATA uint8_t knock_window_end_initial;
static OPENJ7_XDATA uint8_t knock_map_index;
static OPENJ7_XDATA uint8_t knock_rpm1_index;
static OPENJ7_XDATA uint8_t knock_hip_last_rpm1;
static OPENJ7_XDATA uint8_t knock_hip_last_rpm32;
static OPENJ7_BIT knock_hip_config_valid;
static OPENJ7_XDATA uint8_t knock_hip9011_enabled;

/* Параметры 5F9D..5F9F из эталонного BIN; 5F9C остаётся калибруемым. */
static OPENJ7_CODE_CONST const uint8_t knock_hip9011_attenuator = 0x98u;
static OPENJ7_CODE_CONST const uint8_t knock_hip9011_integrator = 0xC0u;
static OPENJ7_CODE_CONST const uint8_t knock_hip9011_channel = 0xE0u;

#if defined(__SDCC) || defined(__C51__)
static void knock_hip9011_delay(uint8_t count)
{
    volatile uint8_t delay;

    while (count != 0u) {
        delay = 0u;
        while (delay < 30u) {
            ++delay;
        }
        --count;
    }
}

static void knock_hip9011_send(uint8_t value)
{
    uint8_t bit_mask = 0x80u;

    KNOCK_HIP_CS = 0;
    knock_hip9011_delay(1u);
    while (bit_mask != 0u) {
        KNOCK_HIP_SCK = 1;
        KNOCK_HIP_MOSI = (value & bit_mask) != 0u ? 1 : 0;
        KNOCK_HIP_SCK = 0;
        knock_hip9011_delay(1u);
        bit_mask >>= 1;
    }
    knock_hip9011_delay(1u);
    KNOCK_HIP_CS = 1;
}

static void knock_hip9011_send_and_latch(uint8_t value)
{
    KNOCK_HIP_ENABLE = 0;
    knock_hip9011_send(value);
    knock_hip9011_delay(1u);
    KNOCK_HIP_ENABLE = 1;
    knock_hip9011_delay(1u);
}

static void knock_hip9011_initialize(void)
{
    uint8_t initial_filter =
        Calibration_Scalar_J7_243_nachalnyy_nomer_tochki_nastroyki_filtra[0];
    uint8_t adc_code;

    KNOCK_HIP_MOSI = 0;
    KNOCK_HIP_SCK = 0;
    KNOCK_HIP_CS = 1;
    KNOCK_HIP_ENABLE = 0;
    knock_hip9011_delay(1u);
    knock_hip9011_send_and_latch(0x41u);
    knock_hip9011_send_and_latch(initial_filter);
    knock_hip9011_send_and_latch(knock_hip9011_channel);
    knock_hip9011_send_and_latch(knock_hip9011_attenuator);

    /* В первой записи устанавливается бит запуска интегратора (5F9E.2). */
    KNOCK_HIP_ENABLE = 0;
    knock_hip9011_send((uint8_t)(knock_hip9011_integrator | 0x04u));
    knock_hip9011_delay(1u);
    KNOCK_HIP_ENABLE = 1;

    /* Схема заводит HIP9011 INTOUT на P7.7; J7ESA выбирает AN7. */
    adc_code = HAL_ADC_Read_Byte(OPENJ7_ADC_SELECTOR_HIP);
    if (g_hal_adc_foreground_byte_valid == 0u) {
        g_sensor_knock_valid = 0u;
    } else {
        g_sensor_knock_valid = 1u;
        knock_adc_baseline = adc_code;
        if (knock_adc_baseline > 7u) {
            knock_adc_baseline = 7u;
        }
    }
    knock_hip9011_delay(1u);
    KNOCK_HIP_ENABLE = 0;
    knock_hip9011_send(knock_hip9011_integrator);
    knock_hip9011_delay(1u);
    KNOCK_HIP_ENABLE = 1;
    knock_hip9011_delay(1u);
    KNOCK_HIP_ENABLE = 0;
}
#else
static void knock_hip9011_initialize(void)
{
    /* Host-сборка не управляет выводами C509. */
}
#endif

static void knock_hip9011_update_calibration(void)
{
#if defined(__SDCC) || defined(__C51__)
    uint8_t attenuator;
    uint8_t filter;

    if (knock_hip_config_valid != 0u
            && knock_hip_last_rpm1 == g_knock_rpm_1
            && knock_hip_last_rpm32 == knock_rpm_runtime32) {
        return;
    }
    attenuator = (uint8_t)(Map_J7_239_tochka_pereklyucheniya_attenyuatora[
        g_knock_rpm_1] | 0x80u);
    attenuator &= 0xBFu;
    filter = (uint8_t)(Map_J7_244_nomer_tochki_nastroyki_filtra_ot_oborotov[
        knock_rpm_runtime32] & 0x3Fu);
    knock_hip9011_send_and_latch(attenuator);
    knock_hip9011_send_and_latch(filter);
    knock_hip_last_rpm1 = g_knock_rpm_1;
    knock_hip_last_rpm32 = knock_rpm_runtime32;
    knock_hip_config_valid = 1u;
#endif
}

static uint8_t normalize_knock_phase(int8_t raw_phase)
{
    uint8_t value = (uint8_t)raw_phase;

    if (value > 0x1Du) {
        value = 0x1Du;
    }
    value = (uint8_t)(value + 0x1Eu - 0x0Bu);
    return value >= 0x1Eu ? (uint8_t)(value - 0x1Eu) : value;
}

static void knock_update_noise_state(uint8_t sample_raw)
{
    uint8_t noise_level = g_knock_noise_accumulator > 0xFFu
        ? 0xFFu : (uint8_t)g_knock_noise_accumulator;
    uint8_t delta = sample_raw >= noise_level
        ? (uint8_t)(sample_raw - noise_level)
        : (uint8_t)(noise_level - sample_raw);
    uint16_t threshold;

    if (knock_noise_calibration_zone_active != 0u
            && Sensor_Get_Coolant_Temperature_Code()
                > Calibration_Scalar_J7_248_porog_temperatury_dlya_aktivizatsii_kalibrovki_urovnya_shuma[0]) {
        knock_noise_product = (uint16_t)delta
            * Calibration_Scalar_J7_249_koeffitsient_obschego_filtra_shuma_dvigatelya[0];
        g_knock_noise_accumulator = (uint16_t)(
            g_knock_noise_accumulator + knock_noise_product);
    }

    threshold = g_knock_noise_low_error != 0u
        ? Calibration_Scalar_J7_251_porog_sbrosa_oshibki_nizkogo_urovnya_shuma[0]
        : Calibration_Scalar_J7_250_porog_detektora_oshibki_nizkogo_urovnya_shuma_dvigatelya[0];
    g_knock_noise_low_error = g_knock_noise_accumulator < threshold ? 1u : 0u;

    /* code_B5E0 выбирает 5F78 или 5F7A по состоянию RAM_24.7. */
    threshold = g_knock_noise_high_error != 0u
        ? Calibration_Scalar_J7_253_porog_sbrosa_oshibki_vysokogo_urovnya_shuma[0]
        : Calibration_Scalar_J7_252_porog_detektora_oshibki_vysokogo_urovnya_shuma_dvigatelya[0];
    g_knock_noise_high_error = g_knock_noise_accumulator >= threshold ? 1u : 0u;

    knock_noise_diagnostic_active =
        g_knock_noise_low_error == 0u && g_knock_noise_high_error == 0u
        && noise_level >= Map_J7_473_minimalnyy_obschiy_uroven_shuma_dlya_diagn[
            knock_rpm_runtime32] ? 1u : 0u;
}

static void knock_update_cylinder_noise(uint8_t channel, uint8_t sample_raw)
{
    uint16_t current = knock_cylinder_noise[channel];
    uint8_t noise_level = current > 0xFFu ? 0xFFu : (uint8_t)current;
    uint8_t delta = sample_raw >= noise_level
        ? (uint8_t)(sample_raw - noise_level)
        : (uint8_t)(noise_level - sample_raw);
    uint16_t increment = (uint16_t)delta
        * Calibration_Scalar_J7_261_koeffitsient_potsilindrovogo_filtra_shuma_dvigatelya[0];

    knock_cylinder_noise[channel] = (uint16_t)(current + increment);
}

static void knock_adjust_hip_integrator(void)
{
#if defined(__SDCC) || defined(__C51__)
    uint8_t level = (uint8_t)g_knock_noise_accumulator;

    if ((uint8_t)(g_knock_noise_accumulator >> 8) != 0u) {
        level = 0xFFu;
    }
    if (level > Calibration_Scalar_J7_242_maks_porog_shuma_dlya_pereklyucheniya_attenyuatora_na_umenshenie[0]
            && knock_integrator_time < 0x10u) {
        knock_integrator_time = (uint8_t)(knock_integrator_time + 8u);
        g_knock_noise_accumulator >>= 1;
    } else if (level < Calibration_Scalar_J7_241_min_porog_shuma_dlya_pereklyucheniya_attenyuatora_na_uvelichenie[0]
            && knock_integrator_time >= 8u) {
        knock_integrator_time = (uint8_t)(knock_integrator_time - 8u);
        g_knock_noise_accumulator <<= 1;
    } else {
        return;
    }
    knock_hip9011_send_and_latch((uint8_t)(0xC0u | knock_integrator_time));
#endif
}

static uint8_t knock_window_contains(uint8_t rpm_index,
    uint8_t phase_position)
{
    uint8_t start = knock_runtime_state_valid != 0u
        ? normalize_knock_phase(
            Map_J7_258_faza_nachala_izmereniya_detonatsii[rpm_index])
        : knock_window_start_initial;
    uint8_t end = knock_runtime_state_valid != 0u
        ? normalize_knock_phase(
            Map_J7_260_faza_okonchaniya_izmereniya_detonatsii[rpm_index])
        : knock_window_end_initial;

    if (start <= end) {
        return phase_position >= start && phase_position <= end ? 1u : 0u;
    }
    return phase_position >= start || phase_position <= end ? 1u : 0u;
}

static uint8_t knock_update_control_zone(void)
{
    uint8_t throttle_index = g_sensor_throttle_raw;
    uint8_t throttle_runtime;
    uint8_t rpm_runtime;
    uint8_t table_index;
    uint8_t table_value;
    uint8_t firing_zone;
    uint8_t calibration_zone;
    uint8_t training_index;
    uint8_t training_value;

    if (throttle_index >= Map_Throttle_Quantizer_101_COUNT) {
        throttle_index = Map_Throttle_Quantizer_101_COUNT - 1u;
    }
    throttle_runtime = Map_Throttle_Quantizer_101[throttle_index];
    rpm_runtime = Calibration_Rpm_Runtime(g_sensor_rpm_raw);

    /* GET_3D_VALUE формирует row*16+column из старших тетрад координат;
     * затем ASM 0x3193 обновляет RAM_2B.5 по битам 0 и 1 ячейки. */
    table_index = (uint8_t)((rpm_runtime & 0xF0u)
        + ((throttle_runtime & 0xF0u) >> 4));
    table_value = Map_J7_254_zona_kontrolya_detonatsii[table_index];
    g_state_2b5 = (uint8_t)((((g_state_2b5 != 0u)
        && ((table_value & 0x02u) != 0u))
        || ((table_value & 0x01u) != 0u)) ? 1u : 0u);
    calibration_zone = Map_J7_246_zona_adaptatsii_po_shumu[table_index];
    /* ASM code_3026 дополнительно проверяет !RAM_2C.2 перед публикацией
     * разрешающего бита. RAM_2C.2 — общий gate перехода: его задают startup
     * и power-recovery, а снимают timer/ADAPT_SSM; это состояние пока не
     * перенесено целиком, поэтому здесь учитывается только bit 4 карты. */
    knock_noise_calibration_zone_active =
        (calibration_zone & 0x10u) != 0u ? 1u : 0u;
    table_value &= knock_pressure_mode != 0u
        ? Calibration_Read_U8(
            Map_J7_316_zona_srabatyvaniya_po_oborotam_davleniyu,
            table_index)
        : Calibration_Read_U8(
            Map_J7_315_zona_srabatyvaniya_po_oborotam_drosselyu,
            table_index);

    firing_zone = Map_J7_256_nomer_zony_po_oborotam_drosselyu[
        table_index];
    g_knock_zone_number = (uint8_t)(firing_zone & 0x0Fu);
    training_index = (uint8_t)((rpm_runtime >> 4) * 10u
        + (((throttle_runtime >> 4) * 10u) >> 4));
    /* Both quantized coordinates are 4-bit values: this expression is 0..159. */
    training_value = Map_J7_255_zona_zapreta_obucheniya_detonatsii[
        training_index];
    /* 0x20 — пустая зона, bit 4 таблицы 255 запрещает обучение. */
    if (g_knock_zone_number == 0u || (firing_zone & 0x20u) != 0u
            || (training_value & 0x10u) != 0u) {
        knock_training_allowed = 0u;
    } else {
        knock_training_allowed = 1u;
    }
    knock_control_zone_active = (uint8_t)(
        ((knock_control_zone_active != 0u
            && (table_value & 0x02u) != 0u) ? 1u : 0u)
        | (table_value & 0x01u));
    return knock_control_zone_active;
}

void Knock_Init(void)
{
    uint8_t channel;

#ifndef OPENJ7_COLD_START
    knock_sensor_error_count = 0u;
    g_knock_sensor_error = 0u;

    g_knock_event_mask = 0u;
    g_knock_event = 0u;
#endif
    g_knock_noise_accumulator =
        Calibration_Scalar_J7_247_nachalnyy_sredniy_uroven_shuma_dvigatelya[0];
#ifndef OPENJ7_COLD_START
    g_knock_rpm_1 = 0u;
    g_knock_zone_number = 0u;
    knock_rpm_index = 0u;
    knock_rpm_runtime = 0u;
    knock_rpm_runtime32 = 0u;
    knock_gbc_coordinate = 0u;
    knock_pressure_mode = 0u;
    knock_update_pending = 0u;
    knock_sample_raw = 0u;
    knock_sample_valid = 0u;
    knock_control_zone_active = 0u;
    g_state_2b5 = 0u;
    knock_training_allowed = 0u;
    knock_noise_calibration_zone_active = 0u;
    knock_adc_baseline = 0u;
    knock_noise_diagnostic_active = 0u;
    g_knock_noise_low_error = 0u;
    g_knock_noise_high_error = 0u;
    knock_noise_product = 0u;
#endif
    knock_sample_threshold = Calibration_Scalar_J7_264_nachalnyy_porog_detonatsii[0];
    knock_relative_threshold = Calibration_Scalar_J7_262_nachalnyy_otnositelnyy_porog_detonatsii[0];
    knock_integrator_time = 8u;
    knock_runtime_state_valid = 0u;
    knock_window_start_initial = normalize_knock_phase(
        Calibration_Scalar_J7_257_nachalnaya_faza_nachala_izmereniya_detonatsii[0]);
    knock_window_end_initial = normalize_knock_phase(
        Calibration_Scalar_J7_259_nachalnaya_faza_okonchaniya_izmereniya_detonatsii[0]);
#ifndef OPENJ7_COLD_START
    knock_map_index = 0u;
    knock_rpm1_index = 0u;
    knock_hip_last_rpm1 = 0u;
    knock_hip_last_rpm32 = 0u;
    knock_hip_config_valid = 0u;
#endif
    Knock_Reset_Learning();
#if defined(__SDCC) || defined(__C51__)
#if defined(OPENJ7_TEST_PHASE)
    knock_hip9011_enabled = 0u;
#else
    knock_hip9011_enabled = Sensors_CTP_HIP9011_Enabled();
    if (knock_hip9011_enabled != 0u) {
        knock_hip9011_initialize();
    }
#endif
#else
    knock_hip9011_enabled = 0u;
#endif
    for (channel = 0u; channel < OPENJ7_KNOCK_CHANNEL_COUNT; ++channel) {
        g_knock_retard[channel] = 0u;
        knock_recovery_count[channel] = 0u;
        knock_min_cycle_count[channel] =
            Calibration_Scalar_J7_268_nachalnoe_minimalnoe_vremya_mezhdu_tsiklami_detonatsii[0];
        knock_cylinder_noise[channel] = g_knock_noise_accumulator;
    }
}

void Knock_Reset_Learning(void)
{
    uint8_t index;

    for (index = 0u; index < KNOCK_LEARNING_CELLS; ++index) {
        g_knock_learning_table[index] = Calibration_Read_Curve(
            Map_J7_176_pamyat_obucheniya_detonatsii_tolko_j7olt, index);
    }
    g_knock_learning_dirty = 0u;
}

#if defined(OPENJ7_ENABLE_TEST_API)
void Knock_Load_Learning_Value(uint8_t index, uint8_t value)
{
    if (index < KNOCK_LEARNING_CELLS) {
        g_knock_learning_table[index] = value;
    }
}

uint8_t Knock_Get_Learning_Value(uint8_t index)
{
    return index < KNOCK_LEARNING_CELLS ? g_knock_learning_table[index] : 0u;
}

#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
void Knock_Clear_Learning_Dirty(void)
{
    g_knock_learning_dirty = 0u;
}
#endif

#if defined(OPENJ7_ENABLE_TEST_API)
#if defined(__SDCC)
static void knock_enter_critical(void) __naked
{
    __asm
        mov     c,0xAF
        clr     0xAF
        clr     a
        rlc     a
        mov     dptr,#_knock_saved_interrupts_enabled
        movx    @dptr,a
        ret
    __endasm;
}

static void knock_leave_critical(void) __naked
{
    __asm
        mov     dptr,#_knock_saved_interrupts_enabled
        movx    a,@dptr
        jz      KNOCK_LEAVE_CRITICAL_DONE
        setb    0xAF
KNOCK_LEAVE_CRITICAL_DONE:
        ret
    __endasm;
}
#else
static void knock_enter_critical(void)
{
#if defined(__C51__)
    knock_saved_interrupts_enabled =
        (KNOCK_IEN0 & KNOCK_EA_MASK) != 0u ? 1u : 0u;
    KNOCK_IEN0 &= (uint8_t)~KNOCK_EA_MASK;
#else
    knock_saved_interrupts_enabled = 0u;
#endif
}

static void knock_leave_critical(void)
{
#if defined(__C51__)
    if (knock_saved_interrupts_enabled != 0u) {
        KNOCK_IEN0 |= KNOCK_EA_MASK;
    }
#endif
}
#endif
#endif

#if defined(OPENJ7_ENABLE_TEST_API)
void Knock_Set_Rpm_Index(uint8_t rpm_index)
{
    knock_rpm_index = rpm_index < Map_J7_179_maksimalnoe_smeschenie_uoz_pri_detonatsii_COUNT
        ? rpm_index
        : (Map_J7_179_maksimalnoe_smeschenie_uoz_pri_detonatsii_COUNT - 1u);
    knock_rpm_runtime32 = knock_rpm_index;
    g_knock_rpm_1 = (uint8_t)(knock_rpm_index * 6u);
}

#endif

void Knock_Set_Runtime_State(uint16_t rpm, uint8_t rpm_runtime,
    uint8_t rpm_runtime32, uint8_t gbc_coordinate,
    uint8_t pressure_mode)
{
    knock_rpm_runtime = rpm_runtime;
    knock_rpm_runtime32 = rpm_runtime32 < Map_J7_265_porog_detonatsii_COUNT
        ? rpm_runtime32
        : (Map_J7_265_porog_detonatsii_COUNT - 1u);
    knock_rpm_index = knock_rpm_runtime32;
    knock_gbc_coordinate = gbc_coordinate;
    knock_pressure_mode = pressure_mode != 0u ? 1u : 0u;
    knock_runtime_state_valid = 1u;
    if (rpm >= 0xFFFDu) {
        rpm = 0u;
    }
    g_knock_rpm_1 = Calibration_Rpm_Quantize_6(rpm);
}

void Knock_Set_Sensor_Level(uint8_t raw_level, uint8_t valid)
{
    knock_sample_raw = raw_level;
    knock_sample_valid = valid != 0u ? 1u : 0u;
}

#if defined(OPENJ7_ENABLE_TEST_API)
void Knock_Notify_Event(uint8_t channel_mask)
{
    knock_enter_critical();

    g_knock_event_mask |= (uint8_t)(channel_mask & KNOCK_EVENT_MASK);
    knock_update_pending = 1u;
    knock_leave_critical();
}

#endif

void Knock_Request_Cycle_Update(void)
{
    /* SETB не теряет запрос при прерывании и атомарен на C509-L. */
    knock_update_pending = 1u;
}

void Knock_Process(void)
{
    uint8_t pending;
    uint8_t events = (uint8_t)(g_knock_event_mask
        | (g_knock_event & KNOCK_EVENT_MASK));
    uint8_t channel;
    uint8_t firing_slot;
    uint8_t active_channel;
    uint8_t positions_per_half_cycle;
    uint8_t phase_position;
    uint8_t in_window;
    uint8_t table_limit;
    uint8_t maximum;
    uint8_t recovery_period;
    uint8_t sample_raw;
    uint8_t sample_valid;
    uint8_t sample_threshold = 0u;
    uint8_t relative_coefficient;
    uint8_t conversion_correction;
    uint16_t conversion_coefficient;
    uint16_t converted_level;
    uint8_t learning_index;
    uint8_t learning_value;

#if defined(__SDCC)
    /* Только этот флаг меняется из INT6; снимок и сброс должны быть атомарны. */
    __critical {
        pending = knock_update_pending;
        knock_update_pending = 0u;
    }
#else
    {
        uint8_t previous_ea = HAL_Interrupts_Save();
        pending = knock_update_pending;
        knock_update_pending = 0u;
        HAL_Interrupts_Restore(previous_ea);
    }
#endif
    if (g_knock_event != 0u) {
        pending = 1u;
    }
    g_knock_event = 0u;
    g_knock_event_mask = 0u;
    sample_raw = knock_sample_raw;
    sample_valid = knock_sample_valid;
    knock_sample_valid = 0u;

    if (pending == 0u) {
        return;
    }

    if (knock_hip9011_enabled != 0u) {
        knock_hip9011_update_calibration();
    }

    if (knock_update_control_zone() == 0u) {
        return;
    }

    if (sample_valid != 0u) {
        knock_update_noise_state(sample_raw);
        if (knock_hip9011_enabled != 0u) {
            knock_adjust_hip_integrator();
        }
    }

    if (Sensor_Get_Coolant_Temperature_Code()
            <= Calibration_Scalar_J7_272_temperatura_vklyucheniya_kontrolya_detonatsii[0]) {
        return;
    }

    firing_slot = (uint8_t)(g_phase_index
        & (OPENJ7_CYLINDER_COUNT - 1u));
    active_channel = Sensors_Get_Firing_Order_Cylinder(firing_slot);
    if (active_channel >= OPENJ7_KNOCK_CHANNEL_COUNT
            || g_teeth_counter == 0u) {
        return;
    }

    if (g_knock_zone_number < KNOCK_LEARNING_ZONES) {
        learning_index = (uint8_t)(active_channel * KNOCK_LEARNING_ZONES
            + g_knock_zone_number);
        learning_value = g_knock_learning_table[learning_index];
        if (g_knock_retard[active_channel] != learning_value) {
            g_knock_retard[active_channel] = learning_value;
        }
    } else {
        learning_index = 0xFFu;
    }
    if (sample_valid != 0u) {
        knock_update_cylinder_noise(active_channel, sample_raw);
    }

#if defined(TRIGGER_60_2)
    /* При 60-2 половина оборота содержит ровно 30 позиций: исходное
     * умножение на 30 и деление на 30 сокращаются без изменения результата. */
    phase_position = (uint8_t)(g_teeth_counter - 1u);
    /* Счётчик датчика ограничен 1..120; три вычитания точно дают mod 30. */
    if (phase_position >= 90u) {
        phase_position = (uint8_t)(phase_position - 90u);
    }
    if (phase_position >= 60u) {
        phase_position = (uint8_t)(phase_position - 60u);
    }
    if (phase_position >= 30u) {
        phase_position = (uint8_t)(phase_position - 30u);
    }
#else
    positions_per_half_cycle = (uint8_t)(TRIGGER_POSITIONS_PER_REV / 2u);
    /* TODO Stage 4: сверить нормировку фазы для прочих профилей ДПКВ. */
    phase_position = (uint8_t)(((uint16_t)(g_teeth_counter - 1u)
        % positions_per_half_cycle) * 30u / positions_per_half_cycle);
#endif
    in_window = knock_window_contains(knock_rpm_index, phase_position);
    events = in_window != 0u
        ? (uint8_t)(events & (uint8_t)(1u << active_channel))
        : 0u;
    if (knock_hip9011_enabled != 0u
            && in_window != 0u && sample_valid != 0u) {
        uint8_t corrected_level = sample_raw > knock_adc_baseline
            ? (uint8_t)(sample_raw - knock_adc_baseline) : 0u;

        knock_map_index = (uint8_t)((knock_rpm_runtime & 0xF0u)
            + ((knock_gbc_coordinate & 0xF0u) >> 4));
        knock_rpm1_index = (uint8_t)((g_knock_rpm_1 & 0xFEu) >> 1);

        conversion_coefficient = Calibration_Read_U16(
            Map_J7_266_koeffitsient_perescheta_v_uroven_detonatsii,
            knock_rpm1_index);
        /* Для Q15 достаточно старших битов; разложение сохраняет округление вниз. */
        converted_level = (uint16_t)corrected_level
            * (uint8_t)(conversion_coefficient >> 8);
        converted_level >>= 7;
        if (((uint16_t)corrected_level
                * (uint8_t)conversion_coefficient) >= 0x8000u) {
            ++converted_level;
        }
        conversion_correction = Map_J7_267_korrektsiya_koeffitsienta_perescheta[
            knock_map_index];
        converted_level = (uint16_t)((converted_level
            * conversion_correction + 0x40u) >> 7);

        knock_sample_threshold = (uint16_t)(
            (uint16_t)(knock_runtime_state_valid != 0u
                ? Map_J7_265_porog_detonatsii[knock_rpm_index]
                : (uint8_t)knock_sample_threshold)
            * Map_J7_240_korrektsiya_poroga_detonatsii[knock_map_index]);
        knock_sample_threshold = (uint16_t)(
            (knock_sample_threshold + 0x40u) >> 7);
        relative_coefficient = knock_runtime_state_valid != 0u
            ? Map_J7_263_otnositelnyy_porog_detonatsii[knock_rpm_runtime32]
            : knock_relative_threshold;
        /* Split the Q8 product into bytes; both partial products fit uint16_t. */
        knock_noise_product = (uint16_t)(g_knock_noise_accumulator >> 8)
            * relative_coefficient;
        knock_noise_product = (uint16_t)(knock_noise_product
            + (((uint16_t)(uint8_t)g_knock_noise_accumulator
                * relative_coefficient) >> 8));
        if (knock_sample_threshold >= 0xFFu
                || knock_noise_product
                    >= (uint16_t)(0xFFu - knock_sample_threshold)) {
            knock_sample_threshold = 0xFFu;
        } else {
            knock_sample_threshold = (uint16_t)(knock_sample_threshold
                + knock_noise_product);
        }
        sample_threshold = (uint8_t)knock_sample_threshold;
        if (converted_level >= sample_threshold) {
            events |= (uint8_t)(1u << active_channel);
        }
    }

    if (sample_valid != 0u && knock_training_allowed != 0u
            && knock_noise_calibration_zone_active != 0u
            && (events & (uint8_t)(1u << active_channel)) == 0u) {
        if (sample_raw > knock_adc_baseline) {
            ++knock_adc_baseline;
        } else if (sample_raw < knock_adc_baseline) {
            --knock_adc_baseline;
        }
    }

    table_limit = (uint8_t)Map_J7_179_maksimalnoe_smeschenie_uoz_pri_detonatsii[
        knock_rpm_index];
    maximum = g_knock_noise_low_error != 0u
            || g_knock_noise_high_error != 0u
            || knock_noise_diagnostic_active == 0u
        ? (table_limit < KNOCK_NOISE_ERROR_LIMIT
            ? table_limit : KNOCK_NOISE_ERROR_LIMIT)
        : table_limit;

    channel = active_channel;
    recovery_period = knock_runtime_state_valid != 0u
        ? Map_J7_271_period_vosstanovleniya_uoz[knock_rpm_index]
        : Calibration_Scalar_J7_270_nachalnyy_period_vosstanovleniya_uoz[0];
    if ((events & (uint8_t)(1u << channel)) != 0u) {
        if (knock_min_cycle_count[channel] != 0u) {
            --knock_min_cycle_count[channel];
        } else {
            uint8_t correction = g_knock_retard[channel];

            knock_min_cycle_count[channel] = knock_runtime_state_valid != 0u
                ? Map_J7_269_minimalnoe_vremya_mezhdu_tsiklami_detonatsii[
                    knock_rpm_runtime32]
                : Calibration_Scalar_J7_268_nachalnoe_minimalnoe_vremya_mezhdu_tsiklami_detonatsii[0];
            if (correction >= maximum
                    || (uint8_t)(maximum - correction) < 4u) {
                correction = maximum;
            } else {
                correction = (uint8_t)(correction + 4u);
            }
            g_knock_retard[channel] = correction;
            if (learning_index != 0xFFu
                    && g_knock_learning_table[learning_index] != correction) {
                g_knock_learning_table[learning_index] = correction;
                g_knock_learning_dirty = 1u;
            }
            knock_recovery_count[channel] = 0u;
        }
    } else if (in_window != 0u) {
        if (knock_min_cycle_count[channel] != 0u) {
            --knock_min_cycle_count[channel];
        }
        if (g_knock_retard[channel] == 0u) {
            knock_recovery_count[channel] = 0u;
            return;
        }
        if (recovery_period == 0u) {
            recovery_period = 1u;
        }
        ++knock_recovery_count[channel];
        if (knock_recovery_count[channel] >= recovery_period) {
            --g_knock_retard[channel];
            if (learning_index != 0xFFu
                    && g_knock_learning_table[learning_index]
                        != g_knock_retard[channel]) {
                g_knock_learning_table[learning_index] = g_knock_retard[channel];
                g_knock_learning_dirty = 1u;
            }
            knock_recovery_count[channel] = 0u;
        }
    } else {
        knock_recovery_count[channel] = 0u;
    }
}

uint8_t Knock_Get_Retard(uint8_t channel)
{
    if (channel >= OPENJ7_KNOCK_CHANNEL_COUNT) {
        return 0u;
    }
    return g_knock_retard[channel];
}

uint8_t Knock_Update_Ignition_State(void)
{
    (void)knock_update_control_zone();
    return g_state_2b5;
}

#if defined(OPENJ7_TEST_DTC_MASK)
void Knock_Test_Set_Diagnostic_Noise(uint8_t channel, uint16_t noise)
{
    knock_cylinder_noise[channel] = noise;
    knock_control_zone_active = 1u;
}

void Knock_Test_Set_Noise_Diagnostic_Flags(uint8_t flags)
{
    g_knock_noise_low_error = (flags & 0x01u) != 0u;
    g_knock_noise_high_error = (flags & 0x02u) != 0u;
}
#endif

void Knock_Update_Sensor_Diagnostic(uint8_t maf_fault)
{
    uint16_t mean;
    uint8_t channel;

    /* code_4EC3: маска публикации DTC не участвует в разрешении монитора.
     * Вызывается один раз на 20 мс, а не на каждом зубе ДПКВ. */
    if (maf_fault != 0u || knock_control_zone_active == 0u
            || (Sensors_Get_Hardware_6051() & 0x08u) == 0u
            || Sensor_Get_Coolant_Temperature_Code()
                <= Calibration_Scalar_J7_272_temperatura_vklyucheniya_kontrolya_detonatsii[0]) {
        return;
    }
    for (channel = 0u; channel < 4u; ++channel) {
        if ((knock_cylinder_noise[channel] >> 8) != 0u) {
            goto decay;
        }
    }
    /* DIAG_DD: порядок ADD/RRC/ADDC важен, это не обычное среднее / 4.
     * Все четыре старших байта уже проверены; промежуточная сумма <= 383. */
    mean = (uint16_t)((knock_cylinder_noise[0]
        + knock_cylinder_noise[1]) >> 1);
    mean = (uint16_t)((mean + ((knock_cylinder_noise[2] + 1u) >> 1)) >> 1);
    mean += (uint16_t)((knock_cylinder_noise[3] + 2u) >> 2);
    if (mean <= Map_J7_473_minimalnyy_obschiy_uroven_shuma_dlya_diagn[
            knock_rpm_runtime32]) {
        /* F985 остаётся FF; ошибка появляется на 256-м, не 255-м отсчёте. */
        if (knock_sensor_error_count == 0xFFu) {
            g_knock_sensor_error = 1u;
        } else {
            ++knock_sensor_error_count;
        }
        return;
    }
decay:
    if (knock_sensor_error_count != 0u) {
        --knock_sensor_error_count;
    } else {
        g_knock_sensor_error = 0u;
    }
}
