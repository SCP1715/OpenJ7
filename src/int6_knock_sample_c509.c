#include "openj7/int6_knock_sample_c509.h"

#include "sensors_config.h"

#if defined(__C51__)
#include <REG509.H>
#elif defined(__SDCC_mcs51)
__sfr __at (0xD8) ADCON0;
__sfr __at (0xD9) ADDATH;
__sfr __at (0xDA) ADDATL;
__sfr __at (0xDC) ADCON1;
#else
#error "int6_knock_sample_c509 requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_int6_knock_sample_c509(uint8_t event_index,
    uint8_t knock_path_enabled, uint8_t flags_28, uint8_t knock_low,
    uint8_t base_knock, uint16_t poll_budget,
    openj7_int6_knock_sample_result *result) OPENJ7_INT6_BANKED_DEF
{
    uint8_t adc_high;
    uint8_t started;

    if (result == 0) {
        return 0U;
    }

    started = (uint8_t)(knock_path_enabled != 0U && event_index == 6U);
    if (started != 0U) {
        ADCON1 = OPENJ7_ADC_SELECTOR_HIP;
        ADDATL = 0U;
        while ((ADCON0 & 0x10U) != 0U && poll_budget != 0U) {
            --poll_budget;
        }
        if ((ADCON0 & 0x10U) != 0U) {
            return 0U;
        }
        adc_high = ADDATH;
    } else {
        adc_high = 0U;
    }

    if (openj7_int6_knock_sample_step(event_index, knock_path_enabled,
            flags_28, knock_low, adc_high, base_knock, 0U, result)
        == 0U) {
        return 0U;
    }
    return 1U;
}
