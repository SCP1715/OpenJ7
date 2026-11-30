#include "openj7/map16_window.h"

uint16_t openj7_map16_window_address(uint8_t cell_offset)
{
    uint8_t dpl = (uint8_t)(0x32U + cell_offset);
    return (uint16_t)(0xFE00U | dpl);
}

uint8_t openj7_c509_read_map16_window_corners(void *context,
    const uint16_t offsets[4], uint8_t values[4]) OPENJ7_GRID_CALLBACK_REENTRANT
{
#if defined(__C51__)
#define OPENJ7_XDATA xdata
    volatile uint8_t xdata *page;
#elif defined(__SDCC_mcs51)
#define OPENJ7_XDATA __xdata
    volatile uint8_t __xdata *page;
#else
    (void)context;
    (void)offsets;
    (void)values;
    return 0U;
#endif

#if defined(__C51__) || defined(__SDCC_mcs51)
    uint8_t i;

    if (context != 0 || offsets == 0 || values == 0) {
        return 0U;
    }
    page = (volatile uint8_t OPENJ7_XDATA *)0xFE00U;
    for (i = 0U; i < 4U; ++i) {
        if (offsets[i] > 0xFFU) {
            return 0U;
        }
        values[i] = page[(uint8_t)openj7_map16_window_address(
            (uint8_t)offsets[i])];
    }
    return 1U;
#endif
}
