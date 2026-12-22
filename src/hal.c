#include "hal.h"
#include "xram_layout.h"

#include "fuel.h"
#include "ignition.h"
#include "calibration.h"
#include "sensors.h"
#include "sensors_config.h"

#if defined(__SDCC)
__sfr __at (0x80) HAL_P0;
__sfr __at (0x90) HAL_P1;
__sfr __at (0xA0) HAL_P2;
__sfr __at (0xB0) HAL_P3;
__sfr __at (0xF8) HAL_P5;
__sfr __at (0xF9) HAL_P9;
__sfr __at (0xFA) HAL_P6;
__sfr __at (0xE8) HAL_P4;
__sfr __at (0x88) HAL_TCON;
__sfr __at (0xA8) HAL_IE;
__sfr __at (0xA9) HAL_IP0;
__sfr __at (0xB9) HAL_IP1;
__sfr __at (0x89) HAL_TMOD;
__sfr __at (0x8A) HAL_TL0;
__sfr __at (0x8B) HAL_TL1;
__sfr __at (0x8C) HAL_TH0;
__sfr __at (0x8D) HAL_TH1;
__sfr __at (0xB4) HAL_PRSC;
#if !defined(OPENJ7_FIXED_LAYOUT)
__sfr __at (0xB1) HAL_SYSCON;
#endif
__sfr __at (0xCC) HAL_T2L;
__sfr __at (0xCD) HAL_T2H;
#if !defined(OPENJ7_FIXED_LAYOUT)
__sfr __at (0xC1) HAL_CCEN;
#endif
__sfr __at (0x9A) HAL_IEN2;
__sfr __at (0xD1) HAL_IRCON1;
__sfr __at (0xB8) HAL_IEN1;
__sfr __at (0xF6) HAL_CMEN;
__sfr __at (0xF7) HAL_CMSEL;
__sfr __at (0xD2) HAL_CML0;
__sfr __at (0xD3) HAL_CMH0;
__sfr __at (0xD4) HAL_CML1;
__sfr __at (0xD5) HAL_CMH1;
__sfr __at (0xD6) HAL_CML2;
__sfr __at (0xD7) HAL_CMH2;
__sfr __at (0xE2) HAL_CML3;
__sfr __at (0xE3) HAL_CMH3;
__sfr __at (0xE4) HAL_CML4;
__sfr __at (0xE5) HAL_CMH4;
__sfr __at (0xE6) HAL_CML5;
__sfr __at (0xE7) HAL_CMH5;
__sfr __at (0xF2) HAL_CML6;
__sfr __at (0xF3) HAL_CMH6;
__sfr __at (0xF4) HAL_CML7;
__sfr __at (0xF5) HAL_CMH7;
__sfr __at (0xC2) HAL_CCL1;
__sfr __at (0xC3) HAL_CCH1;
#if !defined(OPENJ7_FIXED_LAYOUT)
__sfr __at (0xC9) HAL_CC4EN;
#endif
__sfr __at (0xA3) HAL_COMCLRL;
__sfr __at (0xA4) HAL_COMCLRH;
__sfr __at (0xA6) HAL_CLRMSK;
__sfr __at (0x86) HAL_WDTREL;
__sbit __at (0xAE) HAL_WDT;
__sbit __at (0xBE) HAL_SWDT;
__sfr __at (0xD8) HAL_ADCON0;
__sfr __at (0xD9) HAL_ADDATH;
__sfr __at (0xDA) HAL_ADDATL;
__sfr __at (0xDC) HAL_ADCON1;
#elif defined(__C51__)
/* Для стандартных портов/таймеров Keil используйте <reg51.h>. */
#include <reg51.h>
sfr HAL_P0 = 0x80;
sfr HAL_P1 = 0x90;
sfr HAL_P2 = 0xA0;
sfr HAL_P3 = 0xB0;
sfr HAL_P5 = 0xF8;
sfr HAL_P9 = 0xF9;
sfr HAL_P6 = 0xFA;
sfr HAL_P4 = 0xE8;
sfr HAL_TCON = 0x88;
sfr HAL_IE = 0xA8;
sfr HAL_IP0 = 0xA9;
sfr HAL_IP1 = 0xB9;
sfr HAL_TMOD = 0x89;
sfr HAL_TL0 = 0x8A;
sfr HAL_TL1 = 0x8B;
sfr HAL_TH0 = 0x8C;
sfr HAL_TH1 = 0x8D;
sfr HAL_PRSC = 0xB4;
sfr HAL_SYSCON = 0xB1;
sfr HAL_T2L = 0xCC;
sfr HAL_T2H = 0xCD;
sfr HAL_CCEN = 0xC1;
sfr HAL_IEN2 = 0x9A;
sfr HAL_IRCON1 = 0xD1;
sfr HAL_IEN1 = 0xB8;
sfr HAL_CMEN = 0xF6;
sfr HAL_CMSEL = 0xF7;
sfr HAL_CML0 = 0xD2;
sfr HAL_CMH0 = 0xD3;
sfr HAL_CML1 = 0xD4;
sfr HAL_CMH1 = 0xD5;
sfr HAL_CML2 = 0xD6;
sfr HAL_CMH2 = 0xD7;
sfr HAL_CML3 = 0xE2;
sfr HAL_CMH3 = 0xE3;
sfr HAL_CML4 = 0xE4;
sfr HAL_CMH4 = 0xE5;
sfr HAL_CML5 = 0xE6;
sfr HAL_CMH5 = 0xE7;
sfr HAL_CML6 = 0xF2;
sfr HAL_CMH6 = 0xF3;
sfr HAL_CML7 = 0xF4;
sfr HAL_CMH7 = 0xF5;
sfr HAL_CCL1 = 0xC2;
sfr HAL_CCH1 = 0xC3;
sfr HAL_CC4EN = 0xC9;
sfr HAL_COMCLRL = 0xA3;
sfr HAL_COMCLRH = 0xA4;
sfr HAL_CLRMSK = 0xA6;
sfr HAL_WDTREL = 0x86;
sbit HAL_WDT = 0xAE;
sbit HAL_SWDT = 0xBE;
sfr HAL_ADCON0 = 0xD8;
sfr HAL_ADDATH = 0xD9;
sfr HAL_ADDATL = 0xDA;
sfr HAL_ADCON1 = 0xDC;
#else
#error HAL requires SDCC MCS-51 or Keil C51
#endif

#define HAL_ADC_BUSY_MASK 0x10u
#define HAL_ADC_EXTERNAL_START_MASK 0x20u
#define HAL_ADC_CONTINUOUS_MASK 0x08u
#define HAL_TIMER_RUN_FLAGS_MASK 0xF0u
#define HAL_TIMER_RUN_FLAGS 0x50u
#define HAL_SYSCON_RMAP_MASK 0x10u
#define HAL_SYSCON_PMOD_MASK 0x40u
#define HAL_IEN2_ECMP_MASK 0x04u
#define HAL_IEN1_EX6_MASK 0x20u
#define HAL_IE_ET1_MASK 0x08u
#define HAL_IE_EA_MASK 0x80u
#define HAL_TCON_TF1_MASK 0x80u

OPENJ7_XDATA volatile uint16_t g_injector_compare_deadlines[4];
OPENJ7_XDATA volatile uint16_t g_ignition_compare_deadlines[4];
OPENJ7_XDATA volatile uint8_t g_da10_diagnostic_status[4];
/* BIT_BANK занимает последний байт битовой области production. */
static volatile uint8_t hal_crank_signal_lost;
OPENJ7_BIT volatile g_hal_adc_busy;
OPENJ7_BIT g_hal_adc_foreground_byte_valid;

void HAL_Clear_Engine_Compare_Deadlines(void)
#if defined(__SDCC)
    __naked
#endif
{
#if defined(__SDCC)
    __asm
        mov     dptr,#_g_injector_compare_deadlines
        mov     r7,#0x08
        clr     a
HALCLEAR_INJECTOR_DEADLINES:
        movx    @dptr,a
        inc     dptr
        djnz    r7,HALCLEAR_INJECTOR_DEADLINES
        mov     dptr,#_g_ignition_compare_deadlines
        mov     r7,#0x08
HALCLEAR_IGNITION_DEADLINES:
        movx    @dptr,a
        inc     dptr
        djnz    r7,HALCLEAR_IGNITION_DEADLINES
        ret
    __endasm;
#else
    uint8_t index;
    for (index = 0u; index < 4u; ++index) {
        g_injector_compare_deadlines[index] = 0u;
        g_ignition_compare_deadlines[index] = 0u;
    }
#endif
}

#if defined(OPENJ7_CCU_OUTPUTS)
/* Crosswalk R11/124: INJ1..4 = CM2, CM1, CM0, CM3; coils = CM4..CM7. */
#define HAL_CCU_CM_INJECTOR_1 2u
#define HAL_CCU_CM_INJECTOR_2 1u
#define HAL_CCU_CM_INJECTOR_3 0u
#define HAL_CCU_CM_INJECTOR_4 3u
#define HAL_CCU_CM_COIL_1 COIL_1_COMPARE_CHANNEL
#define HAL_CCU_CM_COIL_2 COIL_2_COMPARE_CHANNEL
#define HAL_CCU_CM_COIL_3 COIL_3_COMPARE_CHANNEL
#define HAL_CCU_CM_COIL_4 COIL_4_COMPARE_CHANNEL
#define HAL_COMPARE_ARM_DELAY 2u

#if defined(__SDCC) && defined(OPENJ7_CCU_OUTPUTS) \
    && !defined(OPENJ7_TEST_ALL) && !defined(OPENJ7_SMOKE_TEST) \
    && !defined(OPENJ7_DEBUG) && !defined(OPENJ7_TEST_BENCH)
#define OPENJ7_COMPACT_COMPARE
#endif

typedef struct {
    uint16_t start_deadline;
    uint16_t stop_deadline;
    uint8_t state;
#if !defined(OPENJ7_COMPACT_COMPARE)
    uint8_t channel_number;
    uint8_t output_mask;
#endif
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    uint8_t simulated_active;
#endif
} hal_compare_event_t;

static OPENJ7_XDATA hal_compare_event_t output_events[8];
#if !defined(ROTARY_ENGINE) && defined(OPENJ7_SCHEDULER_ENABLE)
static OPENJ7_XDATA uint16_t async_injector_request_ticks;
static OPENJ7_XDATA uint8_t async_injector_request_mask;
#endif
#define coil_events (output_events + 4)
#define injector_event output_events[HAL_CCU_CM_INJECTOR_1]
#define injector2_event output_events[HAL_CCU_CM_INJECTOR_2]
#define injector3_event output_events[HAL_CCU_CM_INJECTOR_3]
#define injector_channel3_event output_events[HAL_CCU_CM_INJECTOR_4]
#define coil_event coil_events[0]
#define coil2_event coil_events[1]
#define coil3_event coil_events[2]
#define coil4_event coil_events[3]
#endif

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
static OPENJ7_XDATA uint16_t smoke_timer2;
#endif

static volatile uint8_t hal_timer1_divider;
static volatile uint8_t hal_boost_pwm_phase;
static volatile uint8_t hal_boost_pwm_threshold;
#define HAL_BOOST_PWM_OFF 0xFFu
volatile OPENJ7_XDATA uint8_t g_hal_timer1_overrun;
OPENJ7_XDATA uint8_t g_hal_main_cycle_overrun;
OPENJ7_XDATA uint8_t g_hal_processor_reset;
/* Аналог F9B0: без инициализатора, чтобы CRT не стирал признак до чтения.
 * Адрес назначает XSEG, а не чужая фиксированная область J7ESA. */
static volatile OPENJ7_XDATA uint8_t hal_reset_marker;
OPENJ7_XDATA volatile uint8_t g_hal_saved_lambda_threshold_mode;
/* Отдельное состояние остановки. Адреса удерживаемой RAM J7ESA
 * не совпадают с расположением объектов текущей прошивки. */
static volatile OPENJ7_XDATA uint8_t hal_powerdown_knock_counters[64];
static volatile OPENJ7_XDATA uint8_t hal_powerdown_checksum[2];
static OPENJ7_XDATA uint8_t hal_main_cycle_measured;
static volatile uint8_t hal_20ms_tick_pending;
static uint8_t hal_da10_channel_1_8_state = 0x1Fu;
static uint8_t hal_da10_channel_9_16_state = 0x4Fu;
static uint8_t hal_da10_channel_1_8_valid;
static uint8_t hal_da10_channel_9_16_valid;
#if defined(OPENJ7_GENERIC_PIN_API)
static OPENJ7_CODE_CONST uint8_t hal_da10_output_masks[8] = {
    0x01u, 0x02u, 0x04u, 0x08u, 0x10u, 0x20u, 0x40u, 0x80u
};
#endif
volatile uint8_t g_hal_idle_stepper_diagnostic_pending;

static void hal_da10_shift_byte(uint8_t value)
{
    uint8_t bit;

    for (bit = 0u; bit < 8u; ++bit) {
        if ((value & 0x80u) != 0u) {
            HAL_P5 |= 0x08u;
        } else {
            HAL_P5 &= (uint8_t)~0x08u;
        }
        HAL_P5 |= 0x10u;
        HAL_P5 &= (uint8_t)~0x10u;
        value <<= 1;
    }
}

static uint8_t hal_da10_read_shift_byte(uint8_t output)
{
    uint8_t bit;

    for (bit = 0u; bit < 8u; ++bit) {
        uint8_t output_bit = (uint8_t)(output & 0x80u);
        uint8_t input_bit;

        HAL_P5 |= 0x10u;
        input_bit = (HAL_P5 & 0x20u) != 0u ? 1u : 0u;
        if (output_bit != 0u) {
            HAL_P5 |= 0x08u;
        } else {
            HAL_P5 &= (uint8_t)~0x08u;
        }
        output = (uint8_t)((output << 1) | input_bit);
        HAL_P5 &= (uint8_t)~0x10u;
    }
    return output;
}

static void hal_da10_publish(uint8_t command, uint8_t state)
{
    HAL_P5 |= 0x02u;
    HAL_P9 &= 0x7Fu;
    hal_da10_shift_byte(command);
    hal_da10_shift_byte(state);
    HAL_P9 |= 0x80u;
}

void HAL_DA10_Set_LowBank_Mask(uint8_t mask, uint8_t active)
{
    uint8_t next_state = (uint8_t)(hal_da10_channel_1_8_state
        & (uint8_t)~mask);

    if (active != 0u) {
        next_state |= mask;
    }
    if (hal_da10_channel_1_8_valid != 0u
            && next_state == hal_da10_channel_1_8_state) {
        return;
    }

    hal_da10_channel_1_8_state = next_state;
    hal_da10_channel_1_8_valid = 1u;

    /* Исходный F0 выбирает AND для каналов 1..8; P5.1 разрешает канал 2. */
    hal_da10_publish(0xF0u, hal_da10_channel_1_8_state);
}

void HAL_DA10_Set_HighBank_Mask(uint8_t mask, uint8_t active)
{
    uint8_t next_state = (uint8_t)(hal_da10_channel_9_16_state
        & (uint8_t)~mask);

    if (active != 0u) {
        next_state |= mask;
    }
    if (hal_da10_channel_9_16_valid != 0u
            && next_state == hal_da10_channel_9_16_state) {
        return;
    }

    hal_da10_channel_9_16_state = next_state;
    hal_da10_channel_9_16_valid = 1u;
    hal_da10_publish(0xFFu, hal_da10_channel_9_16_state);
}

#if defined(OPENJ7_GENERIC_PIN_API)
void HAL_DA10_Set_Output(uint8_t output, uint8_t active)
{
    uint8_t mask;

    if (output == 0u || output > 16u) {
        return;
    }
    mask = hal_da10_output_masks[(uint8_t)((output - 1u) & 0x07u)];
    if (output <= 8u) {
        HAL_DA10_Set_LowBank_Mask(mask, active);
    } else {
        HAL_DA10_Set_HighBank_Mask(mask, active != 0u ? 1u : 0u);
    }
}
#endif

void HAL_DA10_Stop_Engine_Outputs(void)
{
    HAL_IEN1 &= (uint8_t)~HAL_IEN1_EX6_MASK;
    HAL_CMEN = 0u;
#if defined(OPENJ7_CCU_OUTPUTS)
    injector_event.state = 0u;
    injector2_event.state = 0u;
    injector3_event.state = 0u;
    injector_channel3_event.state = 0u;
    coil_event.state = 0u;
    coil2_event.state = 0u;
    coil3_event.state = 0u;
    coil4_event.state = 0u;
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
    injector_event.simulated_active = 0u;
    injector2_event.simulated_active = 0u;
    injector3_event.simulated_active = 0u;
    injector_channel3_event.simulated_active = 0u;
    coil_event.simulated_active = 0u;
    coil2_event.simulated_active = 0u;
    coil3_event.simulated_active = 0u;
    coil4_event.simulated_active = 0u;
#endif
    HAL_Clear_Engine_Compare_Deadlines();
#endif
    HAL_P4 = 0xFFu;
}

#if defined(__SDCC)
void HAL_Prepare_XRAM_Boot_Handoff(void) __naked
{
    __asm
        ; Образ занимает XDATA приложения, поэтому перед LJMP нельзя вызывать C.
        clr  0xAF
        anl  0xA8,#0xF7
        anl  0xB8,#0xDF
        anl  0x9A,#0xFB
        anl  0x88,#0x3F
        anl  0xD1,#0x0F
        mov  0xF6,#0x00
        mov  0xE8,#0xFF
        orl  0xF8,#0x04
        ret
    __endasm;
}
#else
void HAL_Prepare_XRAM_Boot_Handoff(void)
{
    HAL_IE &= (uint8_t)~(HAL_IE_EA_MASK | HAL_IE_ET1_MASK);
    HAL_IEN1 &= (uint8_t)~HAL_IEN1_EX6_MASK;
    HAL_IEN2 &= (uint8_t)~HAL_IEN2_ECMP_MASK;
    HAL_TCON &= (uint8_t)~(0x40u | HAL_TCON_TF1_MASK);
    HAL_IRCON1 &= 0x0Fu;
    HAL_CMEN = 0u;
    HAL_P4 = 0xFFu;
    HAL_P5 |= 0x04u;
}
#endif

void HAL_Quiesce_Engine_For_Service(void)
{
#if defined(__SDCC)
    __critical {
        HAL_IEN1 &= (uint8_t)~HAL_IEN1_EX6_MASK;
        HAL_IEN2 &= (uint8_t)~HAL_IEN2_ECMP_MASK;
        HAL_IE &= (uint8_t)~HAL_IE_ET1_MASK;
    }
#else
    uint8_t previous_ea = HAL_Interrupts_Save();

    HAL_IEN1 &= (uint8_t)~HAL_IEN1_EX6_MASK;
    HAL_IEN2 &= (uint8_t)~HAL_IEN2_ECMP_MASK;
    HAL_IE &= (uint8_t)~HAL_IE_ET1_MASK;
    HAL_Interrupts_Restore(previous_ea);
#endif
    HAL_Crank_Signal_Lost();
    HAL_Boost_PWM_Set(0u, 0u);
    HAL_DA10_Apply_Engine_Stop_Output_State();
}

void HAL_DA10_Apply_Engine_Stop_Output_State(void)
{
    HAL_DA10_Set_LowBank_Mask(0x58u, 0u);
    HAL_DA10_Set_HighBank_Mask(0x10u, 0u);
}

void HAL_DA10_Read_Diagnostics(void)
{
    HAL_P9 &= (uint8_t)~0x80u;
    g_da10_diagnostic_status[1] = hal_da10_read_shift_byte(0u);
    g_da10_diagnostic_status[0] = hal_da10_read_shift_byte(0u);
    HAL_P9 |= 0x80u;
    HAL_P9 &= (uint8_t)~0x80u;
    g_da10_diagnostic_status[2] = hal_da10_read_shift_byte(0x0Fu);
    g_da10_diagnostic_status[3] = hal_da10_read_shift_byte(0u);
    HAL_P9 |= 0x80u;
}

void HAL_Idle_Stepper_Set_Enabled(uint8_t enabled)
{
    if (enabled != 0u) {
        HAL_P6 |= 0x20u;
    } else {
        HAL_P6 &= (uint8_t)~0x20u;
    }
}

void HAL_Idle_Stepper_Advance(uint8_t phase_offset)
{
    uint8_t phase = (uint8_t)((HAL_P6 & 0x0Au)
        | ((HAL_P6 >> 2) & 0x01u));

    phase = (uint8_t)(phase + phase_offset);
    if ((phase & 0x02u) != 0u) {
        HAL_P6 ^= 0x04u;
    } else {
        HAL_P6 ^= 0x02u;
    }
    g_hal_idle_stepper_diagnostic_pending = 1u;
}

uint8_t HAL_Idle_Stepper_Fault_Inputs(void)
{
    return (uint8_t)((HAL_P6 >> 6) & 0x03u);
}

#if !defined(OPENJ7_FIXED_LAYOUT)
uint8_t HAL_Idle_Stepper_Take_Diagnostic_Pending(void)
{
    uint8_t pending = g_hal_idle_stepper_diagnostic_pending;

    g_hal_idle_stepper_diagnostic_pending = 0u;
    return pending;
}
#endif

#if defined(OPENJ7_CCU_OUTPUTS)
#if !defined(OPENJ7_COMPACT_COMPARE) || defined(ROTARY_ENGINE)
static uint8_t timer_deadline_reached(uint16_t now, uint16_t deadline)
{
    return (int16_t)(now - deadline) >= 0 ? 1u : 0u;
}
#endif

static void write_compare_register(uint8_t channel, uint16_t value)
{
    uint8_t high = (uint8_t)(value >> 8);
    uint8_t low = (uint8_t)value;

    /* C509 принимает пару compare по порядку: старший байт, затем младший. */
    if (channel == 0u) {
        HAL_CMH0 = high;
        HAL_CML0 = low;
    } else if (channel == 1u) {
        HAL_CMH1 = high;
        HAL_CML1 = low;
    } else if (channel == 2u) {
        HAL_CMH2 = high;
        HAL_CML2 = low;
    } else if (channel == 3u) {
        HAL_CMH3 = high;
        HAL_CML3 = low;
    } else if (channel == 4u) {
        HAL_CMH4 = high;
        HAL_CML4 = low;
    } else if (channel == 5u) {
        HAL_CMH5 = high;
        HAL_CML5 = low;
    } else if (channel == 6u) {
        HAL_CMH6 = high;
        HAL_CML6 = low;
    } else if (channel == 7u) {
        HAL_CMH7 = high;
        HAL_CML7 = low;
    }
}

#if !defined(OPENJ7_COMPACT_COMPARE)
static void write_p4_mask(uint8_t mask, uint8_t level)
{
    if (level != 0u) {
        HAL_P4 |= mask;
    } else {
        HAL_P4 &= (uint8_t)~mask;
    }
}
#endif

#if !defined(__SDCC) || defined(OPENJ7_TEST_PHASE)
static uint16_t read_compare_register(uint8_t channel)
{
    uint8_t high;
    uint8_t low;

    if (channel == 4u) {
        high = HAL_CMH4;
        low = HAL_CML4;
    } else if (channel == 5u) {
        high = HAL_CMH5;
        low = HAL_CML5;
    } else if (channel == 6u) {
        high = HAL_CMH6;
        low = HAL_CML6;
    } else {
        high = HAL_CMH7;
        low = HAL_CML7;
    }
    return (uint16_t)(((uint16_t)high << 8) | low);
}
#endif

void HAL_Ignition_Arm_Compare(uint8_t channel_mask, uint16_t compare,
    uint8_t output_level)
#if defined(__SDCC)
    __naked
#endif
{
#if defined(__SDCC)
    (void)channel_mask;
    (void)compare;
    (void)output_level;
    __asm
        mov     a,_hal_crank_signal_lost
        jnz     HALARM_CRANK_SIGNAL_LOST
        mov     a,dpl
        anl     a,#0xf0
        mov     r7,a
        jnz     HALARM_NONZERO
        ret
HALARM_NONZERO:
        mov     a,_HAL_SYSCON
        anl     a,#0x10
        mov     r6,a
        anl     _HAL_SYSCON,#0xef
        mov     a,r7
        cpl     a
        anl     _HAL_CMEN,a
        mov     a,sp
        add     a,#0xfd
        mov     r0,a
        mov     a,@r0
        mov     r4,a
        inc     r0
        mov     a,@r0
        mov     r3,a
        mov     a,r7
        anl     a,#0x10
        jz      HALARM_CH5
        mov     a,r3
        mov     _HAL_CMH4,a
        mov     a,r4
        mov     _HAL_CML4,a
HALARM_CH5:
        mov     a,r7
        anl     a,#0x20
        jz      HALARM_CH6
        mov     a,r3
        mov     _HAL_CMH5,a
        mov     a,r4
        mov     _HAL_CML5,a
HALARM_CH6:
        mov     a,r7
        anl     a,#0x40
        jz      HALARM_CH7
        mov     a,r3
        mov     _HAL_CMH6,a
        mov     a,r4
        mov     _HAL_CML6,a
HALARM_CH7:
        mov     a,r7
        anl     a,#0x80
        jz      HALARM_ALL
        mov     a,r3
        mov     _HAL_CMH7,a
        mov     a,r4
        mov     _HAL_CML7,a
HALARM_ALL:
        mov     a,r7
        orl     _HAL_CMEN,a
        mov     a,sp
        add     a,#0xfc
        mov     r0,a
        mov     a,@r0
        cjne    a,#0x02,HALARM_LEVEL
        sjmp    HALARM_RESTORE
HALARM_LEVEL:
        jnc     HALARM_RESTORE
        jz      HALARM_LOW
        mov     a,r7
        orl     _HAL_P4,a
        sjmp    HALARM_RESTORE
HALARM_LOW:
        mov     a,r7
        cpl     a
        anl     _HAL_P4,a
HALARM_RESTORE:
        anl     _HAL_SYSCON,#0xef
        mov     a,r6
        orl     _HAL_SYSCON,a
        ret
HALARM_CRANK_SIGNAL_LOST:
        ret
    __endasm;
#else
    uint8_t channel;
    uint8_t mask = (uint8_t)(channel_mask & 0xF0u);
    uint8_t rmap = (uint8_t)(HAL_SYSCON & HAL_SYSCON_RMAP_MASK);

    if (mask == 0u || hal_crank_signal_lost != 0u) {
        return;
    }
    HAL_SYSCON &= (uint8_t)~HAL_SYSCON_RMAP_MASK;
    HAL_CMEN &= (uint8_t)~mask;
    for (channel = 4u; channel < 8u; ++channel) {
        uint8_t bit = (uint8_t)(1u << channel);

        if ((mask & bit) != 0u) {
            write_compare_register(channel, compare);
        }
    }
    HAL_CMEN |= mask;
    if (output_level < 2u) {
        write_p4_mask(mask, output_level);
    }
    HAL_SYSCON = (uint8_t)((HAL_SYSCON & (uint8_t)~HAL_SYSCON_RMAP_MASK)
        | rmap);
#endif
}

void HAL_Ignition_Set_Compare_Interrupt(uint8_t enabled)
{
    if (enabled != 0u && hal_crank_signal_lost == 0u) {
        HAL_IEN2 |= HAL_IEN2_ECMP_MASK;
    } else {
        HAL_IEN2 &= (uint8_t)~HAL_IEN2_ECMP_MASK;
    }
}

#if !defined(ROTARY_ENGINE)
#if !defined(__SDCC)
static void ccu_compare_service(void)
{
    uint8_t pending = (uint8_t)(HAL_IRCON1 & 0xF0u);
    uint8_t channel;
    uint8_t previous_ea = HAL_Interrupts_Save();
    uint16_t dwell_ticks = g_ignition_active_dwell_ticks;

    HAL_Interrupts_Restore(previous_ea);

    for (channel = 4u; channel < 8u; ++channel) {
        uint8_t bit = (uint8_t)(1u << channel);

        if ((pending & bit) != 0u) {
            HAL_IRCON1 &= (uint8_t)~bit;
            if ((HAL_P4 & bit) == 0u) {
                uint16_t compare = (uint16_t)(
                    read_compare_register(channel)
                    + dwell_ticks);

                HAL_CMEN &= (uint8_t)~bit;
                write_compare_register(channel, compare);
                HAL_CMEN |= bit;
                HAL_P4 |= bit;
            }
        }
    }
    HAL_IRCON1 &= 0xF0u;
}
#endif

#if defined(__SDCC)
void HAL_CCU_Compare_ISR(void) __interrupt (18) __naked
{
    __asm
        push    acc
        push    b
        push    dpl
        push    dph
        push    psw
        mov     psw,#0x00
        /* ISR использует банк 0, но изменяет только R5–R7. */
        push    0x05
        push    0x06
        push    0x07
        mov     a,_HAL_SYSCON
        anl     a,#0x40
        push    acc
        anl     _HAL_SYSCON,#0xbf
        mov     a,_HAL_IRCON1
        anl     a,#0xf0
        mov     r6,a
        mov     c,0xaf
        clr     0xaf
        mov     dptr,#_g_ignition_active_dwell_ticks
        movx    a,@dptr
        mov     r7,a
        inc     dptr
        movx    a,@dptr
        mov     b,a
        jnc     CCUISR_EA_WAS_DISABLED
        setb    0xaf
CCUISR_EA_WAS_DISABLED:

        mov     a,r6
        jnb     acc.4,CCUISR_CH5
        anl     _HAL_IRCON1,#0xef
        mov     a,_HAL_P4
        anl     a,#0x10
        jnz     CCUISR_CH5
        mov     a,r7
        orl     a,b
        jz      CCUISR_CH5
        mov     a,_HAL_CML4
        add     a,r7
        mov     r5,a
        mov     a,_HAL_CMH4
        addc    a,b
        anl     _HAL_CMEN,#0xef
        mov     _HAL_CMH4,a
        mov     a,r5
        mov     _HAL_CML4,a
        orl     _HAL_CMEN,#0x10
        orl     _HAL_P4,#0x10

CCUISR_CH5:
        mov     a,r6
        jnb     acc.5,CCUISR_CH6
        anl     _HAL_IRCON1,#0xdf
        mov     a,_HAL_P4
        anl     a,#0x20
        jnz     CCUISR_CH6
        mov     a,r7
        orl     a,b
        jz      CCUISR_CH6
        mov     a,_HAL_CML5
        add     a,r7
        mov     r5,a
        mov     a,_HAL_CMH5
        addc    a,b
        anl     _HAL_CMEN,#0xdf
        mov     _HAL_CMH5,a
        mov     a,r5
        mov     _HAL_CML5,a
        orl     _HAL_CMEN,#0x20
        orl     _HAL_P4,#0x20

CCUISR_CH6:
        mov     a,r6
        jnb     acc.6,CCUISR_CH7
        anl     _HAL_IRCON1,#0xbf
        mov     a,_HAL_P4
        anl     a,#0x40
        jnz     CCUISR_CH7
        mov     a,r7
        orl     a,b
        jz      CCUISR_CH7
        mov     a,_HAL_CML6
        add     a,r7
        mov     r5,a
        mov     a,_HAL_CMH6
        addc    a,b
        anl     _HAL_CMEN,#0xbf
        mov     _HAL_CMH6,a
        mov     a,r5
        mov     _HAL_CML6,a
        orl     _HAL_CMEN,#0x40
        orl     _HAL_P4,#0x40

CCUISR_CH7:
        mov     a,r6
        jnb     acc.7,CCUISR_ACK
        anl     _HAL_IRCON1,#0x7f
        mov     a,_HAL_P4
        anl     a,#0x80
        jnz     CCUISR_ACK
        mov     a,r7
        orl     a,b
        jz      CCUISR_ACK
        mov     a,_HAL_CML7
        add     a,r7
        mov     r5,a
        mov     a,_HAL_CMH7
        addc    a,b
        anl     _HAL_CMEN,#0x7f
        mov     _HAL_CMH7,a
        mov     a,r5
        mov     _HAL_CML7,a
        orl     _HAL_CMEN,#0x80
        orl     _HAL_P4,#0x80

CCUISR_ACK:
        anl     _HAL_IRCON1,#0xf0
        pop     acc
        mov     b,a
        mov     a,_HAL_SYSCON
        anl     a,#0xbf
        orl     a,b
        mov     _HAL_SYSCON,a
        pop     0x07
        pop     0x06
        pop     0x05
        pop     psw
        pop     dph
        pop     dpl
        pop     b
        pop     acc
        reti
    __endasm;
}
#elif defined(__C51__)
void HAL_CCU_Compare_ISR(void) __interrupt (18)
{
    uint8_t pmod = (uint8_t)(HAL_SYSCON & HAL_SYSCON_PMOD_MASK);

    HAL_SYSCON &= (uint8_t)~HAL_SYSCON_PMOD_MASK;
    ccu_compare_service();
    HAL_SYSCON = (uint8_t)((HAL_SYSCON & (uint8_t)~HAL_SYSCON_PMOD_MASK)
        | pmod);
}
#endif
#endif

#if defined(OPENJ7_TEST_PHASE)
uint16_t HAL_Smoke_Read_Compare(uint8_t channel)
{
    return channel >= 4u && channel < 8u
        ? read_compare_register(channel) : 0u;
}

uint8_t HAL_Smoke_Compare_Enabled_Mask(void)
{
    return (uint8_t)(HAL_CMEN & 0xF0u);
}

uint8_t HAL_Smoke_Coil_Pin_Mask(void)
{
    return (uint8_t)(HAL_P4 & 0xF0u);
}

void HAL_Smoke_Trigger_CCU_Compare(uint8_t channel_mask)
{
    channel_mask &= 0xF0u;
    HAL_P4 &= (uint8_t)~channel_mask;
    HAL_IRCON1 = (uint8_t)((HAL_IRCON1 & 0x0Fu) | channel_mask);
#if defined(__SDCC)
    HAL_CCU_Compare_ISR();
#else
    ccu_compare_service();
#endif
}
#endif

#if !defined(ROTARY_ENGINE) || !defined(OPENJ7_COMPACT_COMPARE)
static uint8_t schedule_compare_event(uint8_t channel,
    uint16_t start_deadline, uint16_t pulse_ticks)
{
    OPENJ7_XDATA hal_compare_event_t *event = &output_events[channel];
    uint16_t now;
    uint8_t output_mask;
    uint8_t channel_number;

    if (hal_crank_signal_lost != 0u || pulse_ticks == 0u
            || event->state != 0u) {
        return 0u;
    }

    channel_number = channel;
#if !defined(OPENJ7_COMPACT_COMPARE)
    channel_number = event->channel_number;
    output_mask = event->output_mask;
#else
    output_mask = (uint8_t)(1u << channel);
#endif
    now = HAL_Timer2_Get();
#if defined(OPENJ7_COMPACT_COMPARE) && !defined(ROTARY_ENGINE)
    if ((int16_t)(now - start_deadline) >= 0) {
#else
    if (timer_deadline_reached(now, start_deadline) != 0u) {
#endif
        start_deadline = (uint16_t)(now + HAL_COMPARE_ARM_DELAY);
    }

    event->start_deadline = start_deadline;
    event->stop_deadline = (uint16_t)(start_deadline + pulse_ticks);
    event->state = 1u;
    write_compare_register(channel_number, event->start_deadline);
    HAL_CMEN |= output_mask;
#if defined(OPENJ7_COMPACT_COMPARE)
    HAL_P4 |= output_mask;
#else
    write_p4_mask(output_mask, 1u);
#endif
    return 1u;
}
#endif

#if defined(OPENJ7_COMPACT_COMPARE)
/* Компактный дескриптор RPD содержит start16, stop16 и state. */
static void service_compare_event(uint8_t channel) __naked
{
    (void)channel;
    __asm
        push ar6
        push ar7
        ; Индексом дескриптора служит аппаратный канал CM0..CM7.
        mov r4,dpl
        mov a,dpl
        mov b,#5
        mul ab
        add a,#_output_events
        mov dpl,a
        mov r6,a
        mov a,#(_output_events >> 8)
        addc a,b
        mov dph,a
        mov r7,a
        inc dptr
        inc dptr
        inc dptr
        inc dptr
        movx a,@dptr
        jnz 00018$
        ljmp 00015$
    00018$:
        mov r1,a
        ; P4 и CMEN имеют ту же битовую нумерацию, что и канал.
        mov a,#1
        mov b,r4
        jz 00016$
    00017$:
        rl a
        djnz b,00017$
    00016$:
        cpl a
        mov r0,a
        lcall _HAL_Timer2_Get
        mov r2,dpl
        mov r3,dph
        mov dpl,r6
        mov dph,r7
        movx a,@dptr
        mov r5,a
        mov a,r2
        clr c
        subb a,r5
        mov r2,a
        inc dptr
        movx a,@dptr
        mov b,a
        mov a,r3
        subb a,b
        mov r3,a
        cjne r1,#1,00011$
        jnb acc.7,00019$
        ljmp 00015$
    00019$:
    00011$:
        ; Сравнение elapsed >= stop-start работает и для импульсов длиннее
        ; половины диапазона Timer2.
        mov dpl,r6
        mov dph,r7
        inc dptr
        inc dptr
        movx a,@dptr
        clr c
        subb a,r5
        mov r5,a
        inc dptr
        movx a,@dptr
        subb a,b
        mov b,a
        mov a,r3
        clr c
        subb a,b
        jc 00013$
        jnz 00012$
        mov a,r2
        clr c
        subb a,r5
        jc 00013$
    00012$:
        ; Импульс завершён: снять выход и отключить аппаратный compare.
        mov a,r0
        anl _HAL_P4,a
        anl _HAL_CMEN,a
        mov dpl,r6
        mov dph,r7
        inc dptr
        inc dptr
        inc dptr
        inc dptr
        clr a
        movx @dptr,a
        sjmp 00015$
    00013$:
        ; Ожидающий start переключается в режим завершения на stop.
        cjne r1,#1,00015$
        mov a,r0
        anl _HAL_P4,a
        mov dpl,r6
        mov dph,r7
        inc dptr
        inc dptr
        inc dptr
        inc dptr
        mov a,#2
        movx @dptr,a
        mov dpl,r6
        mov dph,r7
        inc dptr
        inc dptr
        movx a,@dptr
        mov r2,a
        inc dptr
        movx a,@dptr
        mov r3,a
        push ar2
        push ar3
        mov dpl,r4
        lcall _write_compare_register
        dec sp
        dec sp
    00015$:
        pop ar7
        pop ar6
        ret
    __endasm;
}
#else
static void service_compare_event(OPENJ7_XDATA hal_compare_event_t *event)
{
    uint8_t state = event->state;
    uint16_t now;
    uint16_t stop;
    uint8_t output_mask;

    if (state == 0u) {
        return;
    }
    now = HAL_Timer2_Get();
    stop = event->stop_deadline;
    if (timer_deadline_reached(now, state == 1u
        ? event->start_deadline : stop) == 0u) {
        return;
    }
    output_mask = event->output_mask;
    if (state == 1u) {
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
        write_p4_mask(output_mask, 1u);
        event->simulated_active = 1u;
#endif
        write_p4_mask(output_mask, 0u);
        if (timer_deadline_reached(now, stop) != 0u) {
            stop = (uint16_t)(now + HAL_COMPARE_ARM_DELAY);
            event->stop_deadline = stop;
        }
        write_compare_register(event->channel_number, stop);
        event->state = 2u;
    } else {
#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
        event->simulated_active = 0u;
#endif
        write_p4_mask(output_mask, 0u);
        HAL_CMEN &= (uint8_t)~output_mask;
        event->state = 0u;
    }
}
#endif
#endif

#if !defined(OPENJ7_CCU_OUTPUTS)
void HAL_Ignition_Arm_Compare(uint8_t channel_mask, uint16_t compare,
    uint8_t output_level)
{
    (void)channel_mask;
    (void)compare;
    (void)output_level;
}

void HAL_Ignition_Set_Compare_Interrupt(uint8_t enabled)
{
    (void)enabled;
}
#endif

void HAL_Init(void)
{
    HAL_IE &= (uint8_t)~HAL_IE_EA_MASK;
    /* RESET_0/code_26CD: сначала причина сброса и старый маркер, затем ноль.
     * До HAL_Init startup очищает только DATA/IDATA, не этот XSEG-объект. */
    /* Ненулевой остаток одновременно хранит флаг и его 60-секундную выдержку. */
#ifdef OPENJ7_COLD_START
    /* Сохраняем маркер до очистки XSEG. Прерывания ещё запрещены,
     * границы рабочей области проверяет сборщик по карте линкера. */
    uint8_t reset_marker = hal_reset_marker;
    volatile __xdata uint8_t *cursor = (volatile __xdata uint8_t *)OPENJ7_XRAM_BOOT_START;
    while ((uint16_t)cursor < OPENJ7_XRAM_COLD_END) {
        *cursor++ = 0u;
    }
#else
    uint8_t reset_marker = hal_reset_marker;
#endif
    g_hal_processor_reset = (HAL_IP0 & 0x40u) != 0u
        && reset_marker != 0x55u ? 60u : 0u;
    hal_reset_marker = 0u;
    /* Compare (IP1.2/IP0.2) должен прерывать длинный Timer1/ADC-путь.
     * Сохраняем PDIR и другие приоритеты, не меняя reset-причины в IP0. */
    HAL_IP1 |= 0x04u;
    /* Сохраняем BD/CLK и оставляем преобразование одиночным, внутренним. */
    HAL_ADCON0 &= (uint8_t)~(HAL_ADC_EXTERNAL_START_MASK |
        HAL_ADC_CONTINUOUS_MASK);
    HAL_ADCON1 = 0x40u;
    g_hal_adc_busy = 0u;
    HAL_Timer_Start();
    hal_timer1_divider = 0u;
    hal_crank_signal_lost = 0u;
    hal_boost_pwm_phase = 0u;
    hal_boost_pwm_threshold = HAL_BOOST_PWM_OFF;
    HAL_P5 |= 0x04u;
#if defined(OPENJ7_CCU_OUTPUTS) && !defined(ROTARY_ENGINE) \
    && defined(OPENJ7_SCHEDULER_ENABLE)
    async_injector_request_mask = 0u;
#endif
    g_hal_timer1_overrun = 0u;
    /* До первого опроса DA10 нулевая XDATA не означает КЗ всех выходов.
     * Пара 11 нейтральна; реальное чтение заменит каждый из четырёх байтов. */
    g_da10_diagnostic_status[0] = 0xFFu;
    g_da10_diagnostic_status[1] = 0xFFu;
    g_da10_diagnostic_status[2] = 0xFFu;
    g_da10_diagnostic_status[3] = 0xFFu;
    hal_20ms_tick_pending = 0u;
    g_hal_main_cycle_overrun = 0u;
    hal_main_cycle_measured = 0u;
    HAL_TL1 = 0xCBu;
    HAL_TH1 = 0xFAu;
    HAL_TCON &= (uint8_t)~HAL_TCON_TF1_MASK;
    HAL_IE |= HAL_IE_ET1_MASK;
    /* DA8 управляет фазами РХХ через P6.1/P6.2; до запуска держим его off. */
    HAL_P6 &= (uint8_t)~0x26u;
}

void HAL_Interrupts_Enable(void)
{
    HAL_IE |= HAL_IE_EA_MASK;
}

void HAL_DA10_Set_P52_PWM_Ticks(uint8_t threshold_ticks, uint8_t enabled)
{
    if (enabled == 0u) {
        hal_boost_pwm_threshold = HAL_BOOST_PWM_OFF;
        HAL_P5 |= 0x04u;
        return;
    }
    if (threshold_ticks > 64u) {
        threshold_ticks = 64u;
    }
    hal_boost_pwm_threshold = threshold_ticks;
    if (threshold_ticks == 0u) {
        HAL_P5 |= 0x04u;
    }
}

void HAL_Boost_PWM_Set(uint8_t duty_percent, uint8_t enabled)
{
    if (enabled == 0u) {
        HAL_DA10_Set_P52_PWM_Ticks(0u, 0u);
        return;
    }
    if (duty_percent > 100u) {
        duty_percent = 100u;
    }
    /* 64/100 = 16/25. При нечётном делителе +12 округляет к ближайшему. */
    HAL_DA10_Set_P52_PWM_Ticks((uint8_t)(
        (((uint16_t)duty_percent << 4) + 12u) / 25u), 1u);
}

static void hal_timer1_service(void)
{
    uint8_t timer_high;
    uint8_t timer_low;
    uint8_t boost_phase;
    uint8_t boost_threshold;

    /* Останавливаем Timer-1 только на согласованный снимок счётчика.
     * EA не закрываем: INT6 и Compare не меняют TH1/TL1, а их задержка
     * при выключенных прерываниях опаснее небольшой ошибки фазы тика. */
    HAL_TCON &= (uint8_t)~0x40u;
    timer_high = HAL_TH1;
    if (timer_high != 0u) {
        HAL_TL1 = 0xFFu;
    }
    timer_low = (uint8_t)(HAL_TL1 + 0xCBu);
    HAL_TL1 = timer_low;
    HAL_TH1 = (uint8_t)(0xFAu + (timer_low < 0xCBu ? 1u : 0u));
    HAL_TCON |= 0x40u;
    boost_threshold = hal_boost_pwm_threshold;
    if (boost_threshold != HAL_BOOST_PWM_OFF) {
        boost_phase = (uint8_t)((hal_boost_pwm_phase + 1u) & 0x3Fu);
        hal_boost_pwm_phase = boost_phase;
        if (boost_phase < boost_threshold) {
            HAL_P5 &= (uint8_t)~0x04u;
        } else {
            HAL_P5 |= 0x04u;
        }
    }
#if !defined(OPENJ7_TEST_BENCH)
    Sensors_VSS_Timer1_ISR((HAL_P3 & 0x20u) != 0u ? 1u : 0u);
    Sensors_Timer1_ISR();
#endif
    if (hal_timer1_divider >= 19u) {
        hal_timer1_divider = 0u;
        if (hal_20ms_tick_pending != 0xFFu) {
            ++hal_20ms_tick_pending;
        }
    } else {
        ++hal_timer1_divider;
    }
}

#if defined(__SDCC)
void HAL_Timer1_ISR(void) __interrupt (3) __naked
{
    /* Обработчик и его C-вызовы собраны для банка 0. Банк 1
     * не зарезервирован линкером и разделяет адреса с DATA. */
    __asm
        push 0x2F
        push acc
        push b
        push dpl
        push dph
        push ar0
        push ar1
        push ar2
        push ar3
        push ar4
        push ar5
        push ar6
        push ar7
        push psw
        mov psw,#0x00
        lcall _hal_timer1_service
        pop psw
        pop ar7
        pop ar6
        pop ar5
        pop ar4
        pop ar3
        pop ar2
        pop ar1
        pop ar0
        pop dph
        pop dpl
        pop b
        pop acc
        pop 0x2F
        ; Как TF1_0/code_8CE: TF1 проверяется после восстановления контекста.
        ; Редкая запись в XDATA сохраняет ACC/DPTR прерванного кода.
        jnb 0x8F,00169$
        push acc
        push dpl
        push dph
        mov dptr,#_g_hal_timer1_overrun
        mov a,#1
        movx @dptr,a
        pop dph
        pop dpl
        pop acc
    00169$:
        reti
    __endasm;
}
#elif defined(__C51__)
void HAL_Timer1_ISR(void) interrupt 3
{
    hal_timer1_service();
    if ((HAL_TCON & HAL_TCON_TF1_MASK) != 0u) {
        g_hal_timer1_overrun = 1u;
    }
}
#endif

uint8_t HAL_Take_20ms_Tick(void)
{
    uint8_t previous_ea = (HAL_IE & HAL_IE_EA_MASK) != 0u ? 1u : 0u;
    uint8_t pending;

    HAL_IE &= (uint8_t)~HAL_IE_EA_MASK;
    pending = hal_20ms_tick_pending;
    if (pending != 0u) {
        --hal_20ms_tick_pending;
    }
    if (previous_ea != 0u) {
        HAL_IE |= HAL_IE_EA_MASK;
    }
    hal_main_cycle_measured = pending;
    return pending != 0u ? 1u : 0u;
}

#if !defined(OPENJ7_FIXED_LAYOUT) || defined(OPENJ7_TEST_ALL) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_EEPROM) \
    || defined(OPENJ7_TEST_BENCH) || defined(OPENJ7_DEBUG)
int16_t HAL_ADC_Read(uint8_t channel)
{
    /* HAL_ADC_Read_Request повторно проверяет диапазон канала. */
    return HAL_ADC_Read_Request((uint8_t)(0x40u | channel));
}
#endif

int16_t HAL_ADC_Read_Request(uint8_t request)
{
    uint8_t result_high;
    uint8_t result_low;
    uint8_t timeout = 0xFFu;
    uint8_t high_byte_only = (uint8_t)(request & 0x80u);

    request &= 0x7Fu;

    /* Разрешены режимы 0x40..0x4E, raw ADC8 selector и точные запросы SPEC. */
#if !defined(OPENJ7_FIXED_LAYOUT) || defined(OPENJ7_TEST_ALL) \
    || defined(OPENJ7_SMOKE_TEST) || defined(OPENJ7_TEST_OLT) \
    || defined(OPENJ7_TEST_EEPROM) || defined(OPENJ7_TEST_BENCH) \
    || defined(OPENJ7_DEBUG)
    /* В production каналы заданы константами и проверены в sensors_config.h. */
    if (request != 0x02u && request != 0x03u && request != 0x07u
            && !(high_byte_only != 0u && request <= 14u)
            && !(high_byte_only != 0u && request == 0x59u)
            && !((request & 0xF0u) == 0x40u
            && (request & 0x0Fu) <= 14u)
            && request != 0x52u && request != 0x56u) {
        return -1;
    }
#endif

    /* Главный цикл может быть прерван Timer1, но сам не вытесняет ISR:
     * одного volatile-флага достаточно, чтобы Timer1 пропустил выборку. */
    if (g_hal_adc_busy != 0u) {
        return -1;
    }
    g_hal_adc_busy = 1u;

    HAL_ADCON1 = request;
    HAL_ADDATL = 0u;
    while ((HAL_ADCON0 & HAL_ADC_BUSY_MASK) != 0u) {
        --timeout;
        if (timeout == 0u) {
            g_hal_adc_busy = 0u;
            return -1;
        }
    }

    result_high = HAL_ADDATH;
    result_low = HAL_ADDATL;
    g_hal_adc_busy = 0u;
    if (high_byte_only != 0u) {
        return (int16_t)result_high;
    }
    return (int16_t)(((uint16_t)result_high << 2) |
        ((uint16_t)result_low >> 6));
}

uint8_t HAL_ADC_Read_Byte(uint8_t channel)
{
    int16_t result = HAL_ADC_Read_Request((uint8_t)(0xC0u | channel));

    if (result < 0) {
        g_hal_adc_foreground_byte_valid = 0u;
        return 0u;
    }
    g_hal_adc_foreground_byte_valid = 1u;
    return (uint8_t)result;
}

#if defined(OPENJ7_GENERIC_PIN_API)
void HAL_Set_Pin(uint8_t port, uint8_t pin, uint8_t state)
{
    uint8_t mask;

    if (pin > 7u || port > 3u) {
        return;
    }

    /* P0 open-drain; P0/P2 также заняты шиной внешней памяти. */
    mask = (uint8_t)(1u << pin);
    switch (port) {
    case 0u:
        HAL_P0 = state != 0u ? (uint8_t)(HAL_P0 | mask)
                             : (uint8_t)(HAL_P0 & (uint8_t)~mask);
        break;
    case 1u:
        HAL_P1 = state != 0u ? (uint8_t)(HAL_P1 | mask)
                             : (uint8_t)(HAL_P1 & (uint8_t)~mask);
        break;
    case 2u:
        HAL_P2 = state != 0u ? (uint8_t)(HAL_P2 | mask)
                             : (uint8_t)(HAL_P2 & (uint8_t)~mask);
        break;
    default:
        HAL_P3 = state != 0u ? (uint8_t)(HAL_P3 | mask)
                             : (uint8_t)(HAL_P3 & (uint8_t)~mask);
        break;
    }
}
#endif

#if defined(OPENJ7_GENERIC_PIN_API) \
    || (defined(OPENJ7_AC_INPUT_PORT) && defined(OPENJ7_AC_INPUT_PIN))
uint8_t HAL_Get_Pin(uint8_t port, uint8_t pin)
{
    uint8_t mask;
    uint8_t value;

    if (pin > 7u || port > 3u) {
        return 0u;
    }

    mask = (uint8_t)(1u << pin);
    switch (port) {
    case 0u:
        value = HAL_P0;
        break;
    case 1u:
        value = HAL_P1;
        break;
    case 2u:
        value = HAL_P2;
        break;
    default:
        value = HAL_P3;
        break;
    }
    return (value & mask) != 0u ? 1u : 0u;
}
#endif

void HAL_Timer_Start(void)
{
    /* PRSC=0xD5 совпадает с J7ESA; Timer-1 считает от fOSC/12. */
    HAL_TCON &= (uint8_t)~HAL_TIMER_RUN_FLAGS_MASK;
    HAL_TMOD = 0x11u;
    HAL_PRSC = 0xD5u;
    HAL_TL0 = 0u;
    HAL_TH0 = 0u;
    HAL_TL1 = 0u;
    HAL_TH1 = 0u;
    HAL_TCON |= HAL_TIMER_RUN_FLAGS;
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
uint16_t HAL_Timer2_Get(void)
{
    return smoke_timer2;
}
#else
/* Снимок Timer 2 сохраняет прежнюю проверку переполнения без C-пролога. */
uint16_t HAL_Timer2_Get(void) __naked
{
    __asm
    001$:
        mov b,_HAL_T2H
        mov dpl,_HAL_T2L
        mov dph,_HAL_T2H
        mov a,dph
        cjne a,b,001$
        ret
    __endasm;
}
#endif

void HAL_Compare_Init(void)
{
    /* CM0..CM7 используют Timer 2 при CMSEL=0; события включает общий
     * планировщик после перевода длительностей в дедлайны Timer 2. */
    HAL_SYSCON &= (uint8_t)~HAL_SYSCON_RMAP_MASK;
    HAL_CMEN = 0u;
    HAL_CMSEL = 0u;
    HAL_IEN2 &= (uint8_t)~HAL_IEN2_ECMP_MASK;
    HAL_IRCON1 &= 0x0Fu;
    if (Sensors_CTP_Momentary_Idle_Enabled() != 0u) {
        HAL_P5 &= (uint8_t)~0x02u;
        HAL_CC4EN = 0x80u;
    } else {
        HAL_P5 &= (uint8_t)~0x02u;
        HAL_CC4EN = 0x98u;
    }
    if (hal_boost_pwm_threshold == HAL_BOOST_PWM_OFF) {
        HAL_P5 |= 0x04u;
    }
#if defined(OPENJ7_CCU_OUTPUTS)
#if !defined(OPENJ7_COMPACT_COMPARE)
    injector_event.channel_number = HAL_CCU_CM_INJECTOR_1;
    injector2_event.channel_number = HAL_CCU_CM_INJECTOR_2;
    injector3_event.channel_number = HAL_CCU_CM_INJECTOR_3;
    injector_channel3_event.channel_number = HAL_CCU_CM_INJECTOR_4;
    coil_event.channel_number = HAL_CCU_CM_COIL_1;
    coil2_event.channel_number = HAL_CCU_CM_COIL_2;
    coil3_event.channel_number = HAL_CCU_CM_COIL_3;
    coil4_event.channel_number = HAL_CCU_CM_COIL_4;
    injector_event.output_mask = 1u << HAL_CCU_CM_INJECTOR_1;
    injector2_event.output_mask = 1u << HAL_CCU_CM_INJECTOR_2;
    injector3_event.output_mask = 1u << HAL_CCU_CM_INJECTOR_3;
    injector_channel3_event.output_mask = 1u << HAL_CCU_CM_INJECTOR_4;
    coil_event.output_mask = 1u << HAL_CCU_CM_COIL_1;
    coil2_event.output_mask = 1u << HAL_CCU_CM_COIL_2;
    coil3_event.output_mask = 1u << HAL_CCU_CM_COIL_3;
    coil4_event.output_mask = 1u << HAL_CCU_CM_COIL_4;
#endif
    /* Стартовые состояния XDATA обнуляет startup-код до вызова HAL_Init. */
    HAL_P4 = (uint8_t)((HAL_P4 & 0x0Fu) | 0xF0u);
#endif
}

#if defined(__SDCC) && !defined(OPENJ7_TEST_ALL) \
    && !defined(OPENJ7_SMOKE_TEST) && !defined(OPENJ7_DEBUG)
void HAL_DRT_Output_Pulse(uint8_t accumulator_high) __naked
{
    /* code_22A1: аппаратная последовательность ДРТ, включая перенос COMCL1. */
    __asm
        anl 0xa6,#0xfd
        clr 0xae
        setb 0xf9
        mov a,dpl
        mov 0xc2,a
        setb 0xae
        mov a,0xc2
        add a,#0x94
        mov r2,a
        mov a,0xc3
        addc a,#0
        mov 0xa4,a
        mov a,r2
        mov 0xa3,a
        orl 0xa6,#0x02
        ret
    __endasm;
}
#else
void HAL_DRT_Output_Pulse(uint8_t accumulator_high)
{
    (void)accumulator_high;
}
#endif

#if defined(ROTARY_ENGINE)
#if defined(OPENJ7_COMPACT_COMPARE)
/* В RPD профиль вызывает общий планировщик импульсов прямо из INT6. */
void HAL_Rotary_Schedule_Pulse(uint8_t channel, uint16_t end, uint16_t ticks) __naked
{
    (void)channel;
    (void)end;
    (void)ticks;
    /* В ISR используем вход через регистры, чтобы не складывать те же
     * параметры на стек второй раз. */
    __asm
        mov r1,dpl
        mov a,dpl
        mov b,#5
        mul ab
        add a,#_output_events
        mov dpl,a
        mov r6,a
        mov a,#(_output_events >> 8)
        addc a,b
        mov dph,a
        mov r7,a
        inc dptr
        inc dptr
        inc dptr
        inc dptr
        movx a,@dptr
        jnz 00025$
        mov a,sp
        add a,#-5
        mov r0,a
        mov a,@r0
        mov r4,a
        inc r0
        mov a,@r0
        mov r5,a
        inc r0
        mov a,@r0
        clr c
        subb a,r4
        mov r2,a
        inc r0
        mov a,@r0
        subb a,r5
        mov r3,a
        lcall _HAL_Timer2_Get
        mov a,dpl
        add a,#2
        mov dpl,a
        mov a,dph
        addc a,#0
        mov dph,a
        mov a,dpl
        clr c
        subb a,r2
        mov a,dph
        subb a,r3
        jnb acc.7,00025$
        ; Старт попал в будущее: запись таблицы и регистра сравнения.
        mov dpl,r6
        mov dph,r7
        mov a,r2
        movx @dptr,a
        inc dptr
        mov a,r3
        movx @dptr,a
        inc dptr
        mov a,r2
        add a,r4
        movx @dptr,a
        inc dptr
        mov a,r3
        addc a,r5
        movx @dptr,a
        inc dptr
        mov a,#1
        movx @dptr,a
        mov a,#1
        mov b,r1
        jz 00026$
    00027$:
        rl a
        djnz b,00027$
    00026$:
        push acc
        push ar2
        push ar3
        mov dpl,r1
        lcall _write_compare_register
        dec sp
        dec sp
        pop acc
        orl _HAL_CMEN,a
        orl _HAL_P4,a
        mov dpl,#1
        ret
    00025$:
        ret
    __endasm;
}
#elif defined(ROTARY_ENGINE)
void HAL_Rotary_Schedule_Pulse(uint8_t channel, uint16_t end, uint16_t ticks)
{
    uint16_t start = (uint16_t)(end - ticks);

    /* Событие, которое уже опоздало к программированию, пропускается. */
    if (!timer_deadline_reached((uint16_t)(HAL_Timer2_Get() + HAL_COMPARE_ARM_DELAY),
                                start)) {
                (void)schedule_compare_event(channel, start, ticks);
    }
}
#endif
#endif

#if !defined(ROTARY_ENGINE)
void HAL_Schedule_Events(void)
{
    if (hal_crank_signal_lost != 0u) {
        g_injector_deadline = 0u;
        g_ignition_deadline = 0u;
        return;
    }
    g_injector_deadline = g_injector_compare_deadlines[0];
    g_ignition_deadline = g_ignition_compare_deadlines[0];

#if defined(OPENJ7_CCU_OUTPUTS) && \
    defined(OPENJ7_SCHEDULER_ENABLE)
    uint8_t channel;
    if (g_injector_pulse_ticks != 0u) {
        /* Стендовый smoke-пульс общий для каналов; фазу цилиндров он не задаёт. */
        for (channel = 0u; channel < 4u; ++channel) {
            uint16_t start = g_injector_compare_deadlines[channel];
            if (start != 0u) {
                uint8_t compare_channel = channel < 3u
                    ? (uint8_t)(2u - channel) : 3u;
                (void)schedule_compare_event(compare_channel, start,
                    g_injector_pulse_ticks);
            }
        }
    }
    if (async_injector_request_mask != 0u) {
        uint8_t mask = async_injector_request_mask;
        uint16_t start = (uint16_t)(HAL_Timer2_Get()
            + HAL_COMPARE_ARM_DELAY);

        /* ASM пытается поставить второй импульс после основного и
         * пропускает занятый канал; отложенной очереди в оригинале нет. */
        for (channel = 0u; mask != 0u; ++channel, mask >>= 1) {
            if ((mask & 1u) != 0u) {
                (void)schedule_compare_event(channel, start,
                    async_injector_request_ticks);
            }
        }
        async_injector_request_mask = 0u;
    }
    /* Стандартный профиль программирует события по фронтам ДПКВ. */
    if (g_ignition_advance_ticks != 0u && g_ignition_dwell_ticks != 0u) {
        for (channel = 0u; channel < 4u; ++channel) {
            uint16_t start = g_ignition_compare_deadlines[channel];
            if (start != 0u) {
                (void)schedule_compare_event((uint8_t)(channel + 4u),
                    start, g_ignition_dwell_ticks);
            }
        }
    }
#endif
}
#endif

void HAL_Request_Async_Injection(uint8_t compare_channel_mask,
    uint16_t pulse_ticks)
{
#if defined(OPENJ7_CCU_OUTPUTS) && \
    defined(OPENJ7_SCHEDULER_ENABLE) && !defined(ROTARY_ENGINE)
    async_injector_request_ticks = pulse_ticks;
    async_injector_request_mask = pulse_ticks != 0u
        && hal_crank_signal_lost == 0u
        ? (uint8_t)(compare_channel_mask & 0x0Fu) : 0u;
#else
    (void)compare_channel_mask;
    (void)pulse_ticks;
#endif
}

void HAL_Compare_Service(void)
{
#if defined(OPENJ7_CCU_OUTPUTS) && \
    defined(OPENJ7_SCHEDULER_ENABLE)
#if defined(OPENJ7_COMPACT_COMPARE)
    uint8_t channel;
    for (channel = 0u; channel != 8u; ++channel) {
        service_compare_event(channel);
    }
#else
    OPENJ7_XDATA hal_compare_event_t *event;
    for (event = output_events; event != output_events + 8; ++event) {
        service_compare_event(event);
    }
#endif
#endif
}

void HAL_Watchdog_Request_Reset(void) __naked
{
    __asm
001$:
        sjmp 001$
    __endasm;
}

void HAL_Watchdog_Feed(void)
{
    HAL_WDTREL = 0x80u;
    HAL_WDT = 1;
    HAL_SWDT = 1;
}

#if defined(__SDCC)
void HAL_Powerdown_Store_Checksum(uint8_t run_seconds) __naked
{
    (void)run_seconds;
    /* code_41D5 сохраняет признак ДК после работы двигателя. */
    __asm
        anl 0xa8,#0x7f
        mov a,dpl
        jz 016$
        mov dptr,#_g_hal_saved_lambda_threshold_mode
        mov c,_g_sensor_lambda_standard_thresholds
        clr a
        rlc a
        movx @dptr,a
016$:
        mov 0x86,#0x80
        setb 0xae
        setb 0xbe
        mov r2,#0x40
        mov dptr,#_hal_powerdown_knock_counters
    011$:
        movx a,@dptr
        jb acc.7,012$
        clr a
        movx @dptr,a
    012$:
        inc dptr
        djnz r2,011$
        mov r6,#1
        mov r7,#0
        mov dptr,#0xfd00
        mov r3,#2
    013$:
        mov r4,#0
    014$:
        movx a,@dptr
        add a,r6
        mov r6,a
        mov a,r7
        addc a,#0
        mov r7,a
        inc dptr
        djnz r4,014$
        djnz r3,013$
        mov dptr,#_hal_powerdown_knock_counters
        mov r4,#0x40
    015$:
        movx a,@dptr
        add a,r6
        mov r6,a
        mov a,r7
        addc a,#0
        mov r7,a
        inc dptr
        djnz r4,015$
        mov dptr,#_hal_powerdown_checksum
        mov a,r6
        movx @dptr,a
        inc dptr
        mov a,r7
        movx @dptr,a
        ret
    __endasm;
}
#else
void HAL_Powerdown_Store_Checksum(uint8_t run_seconds)
{
    volatile OPENJ7_XDATA uint8_t *memory;
    uint16_t address;
    uint16_t sum = 1u;

    HAL_IE &= (uint8_t)~HAL_IE_EA_MASK;
    if (run_seconds != 0u) {
        g_hal_saved_lambda_threshold_mode = g_sensor_lambda_standard_thresholds;
    }
    HAL_WDTREL = 0x80u;
    HAL_WDT = 1;
    HAL_SWDT = 1;
    memory = (volatile OPENJ7_XDATA uint8_t *)0xFD00u;
    for (address = 0u; address < 0x0200u; ++address) {
        sum = (uint16_t)(sum + memory[address]);
    }
    memory = hal_powerdown_knock_counters;
    for (address = 0u; address < sizeof(hal_powerdown_knock_counters); ++address) {
        if ((memory[address] & 0x80u) == 0u) {
            memory[address] = 0u;
        }
        sum = (uint16_t)(sum + memory[address]);
    }

    hal_powerdown_checksum[0] = (uint8_t)sum;
    hal_powerdown_checksum[1] = (uint8_t)(sum >> 8);
}
#endif

#if defined(__SDCC)
void HAL_Powerdown_Delay_Sample_Interval(void) __naked
{
    /* RESET_0: сохраняем исходные 0x69 × 256 итераций DJNZ. */
    __asm
        mov r3,#0x69
        mov r4,#0
001$:
        djnz r4,001$
        djnz r3,001$
        ret
    __endasm;
}
#else
void HAL_Powerdown_Delay_Sample_Interval(void)
{
    volatile uint8_t outer = 0x69u;
    volatile uint8_t inner;

    do {
        inner = 0u;
        do {
            --inner;
        } while (inner != 0u);
    } while (--outer != 0u);
}
#endif

#if !defined(__SDCC) || !defined(OPENJ7_FIXED_LAYOUT)
void HAL_Powerdown_Begin_Final_Wait(void)
{
    HAL_CCEN = 0u;
    HAL_CC4EN = 0u;
    HAL_SYSCON = 0u;
}
#endif

void HAL_Powerdown_Abort_To_Run(void)
{
    /* code_B304: восстановление выходов и входа ДПКВ. */
    HAL_DA10_Set_LowBank_Mask(0x48u, 1u);
    HAL_DA10_Set_HighBank_Mask(0x10u, 0u);
    HAL_IEN1 |= HAL_IEN1_EX6_MASK;
}

void HAL_Powerdown_Enter_Final(void)
{
    HAL_DA10_Set_HighBank_Mask(0x40u, 0u);
    hal_reset_marker = 0xA5u;
    HAL_P9 |= 0x01u;

    /* code_42DA включает WDT и SWDT один раз, после чего ждёт сброса. */
    HAL_WDT = 1;
    HAL_SWDT = 1;
    for (;;) {
    }
}

#if defined(OPENJ7_TEST_ALL) || defined(OPENJ7_SMOKE_TEST) \
    || defined(OPENJ7_DEBUG)
void HAL_Smoke_Advance_Timer2(uint16_t ticks)
{
    smoke_timer2 = (uint16_t)(smoke_timer2 + ticks);
}

uint8_t HAL_Smoke_Injector_Active(void)
{
#if defined(OPENJ7_CCU_OUTPUTS)
    return injector_event.simulated_active;
#else
    return 0u;
#endif
}

uint8_t HAL_Smoke_Coil_Active(void)
{
    return HAL_Smoke_Coil_Active_Mask() != 0u ? 1u : 0u;
}

uint8_t HAL_Smoke_Coil_Active_Mask(void)
{
#if defined(OPENJ7_CCU_OUTPUTS)
    return (uint8_t)(coil_event.simulated_active |
        (uint8_t)(coil2_event.simulated_active << 1) |
        (uint8_t)(coil3_event.simulated_active << 2) |
        (uint8_t)(coil4_event.simulated_active << 3));
#else
    return 0u;
#endif
}
#endif

void HAL_Main_Cycle_Complete(void)
{
    /* J7ESA code_5DF2 записывает RAM_29.0 в F9C2.0: новый 20-мс
     * запрос к концу работы означает опоздание цикла, а не отказ датчика. */
    /* В отличие от RESET_0 C-loop не ждёт тик на входе. Без этого gate
     * обычный запрос между быстрыми проходами давал бы ложный 1611. */
    if (hal_main_cycle_measured != 0u) {
        /* Сравниваем с длиной очереди до принятия тика. Старый backlog
         * не считается новым опозданием принятого прохода. */
        g_hal_main_cycle_overrun = hal_20ms_tick_pending >= hal_main_cycle_measured;
        hal_main_cycle_measured = 0u;
    }
}

void HAL_Watchdog_Request_Clean_Reset(void)
{
    /* В J7ESA восстановление питания делает LJMP RESET_0, а C-порт
     * использует WDT. Маркер code_59D5 отличает такой запрос от аварии. */
    hal_reset_marker = 0x55u;
    HAL_Watchdog_Request_Reset();
}

#if defined(OPENJ7_TEST_DTC_MASK)
void HAL_Test_Set_Reset_State(uint8_t cause, uint8_t marker)
{
    HAL_IP0 = cause;
    hal_reset_marker = marker;
}

void HAL_Test_Set_20ms_Pending(uint8_t pending)
{
    hal_20ms_tick_pending = pending;
}
#endif

#if !defined(__SDCC)
uint8_t HAL_Interrupts_Save(void)
{
    uint8_t previous = (uint8_t)(HAL_IE & HAL_IE_EA_MASK);

    HAL_IE &= (uint8_t)~HAL_IE_EA_MASK;
    return previous;
}

void HAL_Interrupts_Restore(uint8_t state)
{
    if ((state & HAL_IE_EA_MASK) != 0u) {
        HAL_IE |= HAL_IE_EA_MASK;
    }
}
#endif

void HAL_Crank_Signal_Lost(void)
{
    /* Вызывающий код уже выключил EX6 и ECMP короткой секцией; длительная
     * очистка выходов не блокирует таймерные и последовательные прерывания. */
    hal_crank_signal_lost = 1u;
    HAL_IEN2 &= (uint8_t)~HAL_IEN2_ECMP_MASK;
    HAL_DA10_Stop_Engine_Outputs();
#if defined(OPENJ7_CCU_OUTPUTS)
    {
        uint8_t channel;
        uint8_t saved_syscon = (uint8_t)(HAL_SYSCON
            & (HAL_SYSCON_RMAP_MASK | HAL_SYSCON_PMOD_MASK));

        HAL_SYSCON &= (uint8_t)~(HAL_SYSCON_RMAP_MASK
            | HAL_SYSCON_PMOD_MASK);
        for (channel = 0u; channel < 8u; ++channel) {
            write_compare_register(channel, 0u);
        }
        HAL_SYSCON = (uint8_t)((HAL_SYSCON
            & (uint8_t)~(HAL_SYSCON_RMAP_MASK | HAL_SYSCON_PMOD_MASK))
            | saved_syscon);
    }
#if !defined(ROTARY_ENGINE) && defined(OPENJ7_SCHEDULER_ENABLE)
    async_injector_request_mask = 0u;
    async_injector_request_ticks = 0u;
#endif
#endif
    HAL_IRCON1 &= 0x0Fu;
    g_injector_pulse_ticks = 0u;
    g_ignition_advance_ticks = 0u;
    g_ignition_dwell_ticks = 0u;
    g_ignition_active_dwell_ticks = 0u;
}

void HAL_Crank_Signal_Restored(void)
{
    hal_crank_signal_lost = 0u;
}

