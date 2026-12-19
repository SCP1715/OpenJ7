#include "openj7/timer0_event_c509.h"

#include "openj7/timer0_event.h"
#include "sensors_config.h"

#if defined(__C51__)
#include <REG509.H>
sbit OPENJ7_TIMER0_P1_5 = 0x95;
#elif defined(__SDCC_mcs51)
__sbit __at (0xAF) EAL;
__sfr __at (0x88) TCON;
__sfr __at (0x89) TMOD;
__sfr __at (0x8A) TL0;
__sfr __at (0x8B) TL1;
__sfr __at (0x8C) TH0;
__sfr __at (0x8D) TH1;
__sfr __at (0xD8) ADCON0;
__sfr __at (0xD9) ADDATH;
__sfr __at (0xDA) ADDATL;
__sfr __at (0xDC) ADCON1;
__sbit __at (0x8C) TR0;
__sbit __at (0x8E) TR1;
__sbit __at (0x95) OPENJ7_TIMER0_P1_5;
__idata __at (0x28) volatile uint8_t OPENJ7_INT6_FLAGS_BYTE;
__idata __at (0x4D) volatile uint8_t OPENJ7_INT6_KNOCK_BASE;
__idata __at (0x4C) volatile uint8_t OPENJ7_INT6_TIMER0_START_INDEX;
__idata __at (0x72) volatile uint8_t OPENJ7_INT6_TIMER0_STOP_INDEX;
__idata __at (0x74) volatile uint8_t OPENJ7_INT6_TIMER0_CAPTURE_LOW;
__idata __at (0x75) volatile uint8_t OPENJ7_INT6_TIMER0_CAPTURE_HIGH;
#else
#error "timer0_event_c509 requires Keil C51 or SDCC MCS-51"
#endif

#if defined(__C51__)
volatile unsigned char idata OPENJ7_INT6_FLAGS_BYTE _at_ 0x28;
volatile unsigned char idata OPENJ7_INT6_KNOCK_BASE _at_ 0x4D;
volatile unsigned char idata OPENJ7_INT6_TIMER0_START_INDEX _at_ 0x4C;
volatile unsigned char idata OPENJ7_INT6_TIMER0_STOP_INDEX _at_ 0x72;
volatile unsigned char idata OPENJ7_INT6_TIMER0_CAPTURE_LOW _at_ 0x74;
volatile unsigned char idata OPENJ7_INT6_TIMER0_CAPTURE_HIGH _at_ 0x75;
#endif

void openj7_timer0_event_c509_initialize(void)
{
    TR0 = 0;
    TR1 = 0;
    TMOD = 0x15U;
    TL0 = 0U;
    TH0 = 0U;
    TL1 = 0U;
    TH1 = 0U;
}

uint8_t openj7_timer0_event_c509_set_indices(uint8_t start_index,
    uint8_t stop_index)
{
    uint8_t previous_eal;

    if (start_index >= 0x1EU || stop_index >= 0x1EU) {
        return 0U;
    }

    previous_eal = (uint8_t)EAL;
    EAL = 0U;
    OPENJ7_INT6_TIMER0_STOP_INDEX = stop_index;
    OPENJ7_INT6_TIMER0_START_INDEX = start_index;
    EAL = previous_eal;
    return 1U;
}

uint8_t openj7_timer0_event_c509(uint8_t path_enabled,
    uint8_t event_index, uint8_t start_index, uint8_t stop_index,
    uint16_t *captured_count)
{
    uint8_t actions = openj7_timer0_event_plan(path_enabled, event_index,
        start_index, stop_index);

    if ((actions & OPENJ7_TIMER0_EVENT_START) != 0U) {
        TR0 = 0;
        TL0 = 0U;
        TH0 = 0U;
        TR0 = 1;
    }

    if ((actions & OPENJ7_TIMER0_EVENT_CAPTURE) != 0U) {
        TR0 = 0;
        OPENJ7_INT6_TIMER0_CAPTURE_LOW = TL0;
        OPENJ7_INT6_TIMER0_CAPTURE_HIGH = TH0;
        if (captured_count != 0) {
            *captured_count = (uint16_t)(
                ((uint16_t)OPENJ7_INT6_TIMER0_CAPTURE_HIGH << 8)
                | (uint16_t)OPENJ7_INT6_TIMER0_CAPTURE_LOW);
        }
    }

    return actions;
}

uint8_t openj7_timer0_event_c509_dispatch(uint8_t event_index,
    uint16_t *captured_count)
{
    return openj7_timer0_event_c509(
        1U, event_index, OPENJ7_INT6_TIMER0_START_INDEX,
        OPENJ7_INT6_TIMER0_STOP_INDEX, captured_count);
}

uint8_t openj7_int6_event_route_c509_dispatch(uint8_t event_index,
    uint16_t adc_poll_budget, uint16_t *captured_count)
    OPENJ7_INT6_BANKED_DEF
{
    uint8_t flags_28 = OPENJ7_INT6_FLAGS_BYTE;
    uint8_t adc_high;
    uint16_t remaining_poll_budget;

    if ((flags_28 & 0x80U) == 0U) {
        (void)openj7_timer0_event_c509_dispatch(event_index,
            captured_count);
        return OPENJ7_INT6_ROUTE_TIMER0;
    }

    if (event_index == OPENJ7_INT6_TIMER0_START_INDEX) {
        OPENJ7_TIMER0_P1_5 = 1;
    }
    if (event_index == OPENJ7_INT6_TIMER0_STOP_INDEX) {
        OPENJ7_TIMER0_P1_5 = 0;
    }

    if (event_index == 6U) {
        OPENJ7_INT6_FLAGS_BYTE = (uint8_t)(flags_28 | 0x08U);
        ADCON1 = OPENJ7_ADC_SELECTOR_HIP;
        ADDATL = 0U;
        remaining_poll_budget = adc_poll_budget;
        while ((ADCON0 & 0x10U) != 0U && remaining_poll_budget != 0U) {
            --remaining_poll_budget;
        }
        if ((ADCON0 & 0x10U) != 0U) {
            return OPENJ7_INT6_ROUTE_ERROR;
        }
        adc_high = ADDATH;
        if (adc_high < OPENJ7_INT6_KNOCK_BASE) {
            OPENJ7_INT6_TIMER0_CAPTURE_LOW = 0U;
        } else {
            OPENJ7_INT6_TIMER0_CAPTURE_LOW =
                (uint8_t)(adc_high - OPENJ7_INT6_KNOCK_BASE);
        }
        OPENJ7_INT6_TIMER0_CAPTURE_HIGH = 0U;
    }

    return OPENJ7_INT6_ROUTE_P1_5_KNOCK;
}
