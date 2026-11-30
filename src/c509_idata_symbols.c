#include "openj7/c509_idata_symbols.h"

#if defined(__C51__)
typedef volatile unsigned char idata *openj7_idata_pointer;
static openj7_idata_pointer const idata_bytes =
    (openj7_idata_pointer)0U;
volatile unsigned char xdata OPENJ7_C509_IDATA_SHADOW[0x33] _at_ 0xFF00;
#elif defined(__SDCC_mcs51)
typedef volatile __idata uint8_t *openj7_idata_pointer;
static openj7_idata_pointer const idata_bytes =
    (openj7_idata_pointer)0U;
__xdata __at (0xFF00) volatile uint8_t OPENJ7_C509_IDATA_SHADOW[0x33];
#else
#error "c509_idata_symbols requires Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_c509_idata_read(uint8_t address)
{
    if (address >= 0x91U && address <= 0xC3U) {
        return OPENJ7_C509_IDATA_SHADOW[(uint8_t)(address - 0x91U)];
    }
    return idata_bytes[address];
}

void openj7_c509_idata_write(uint8_t address, uint8_t value)
{
    if (address >= 0x91U && address <= 0xC3U) {
        OPENJ7_C509_IDATA_SHADOW[(uint8_t)(address - 0x91U)] = value;
    } else {
        idata_bytes[address] = value;
    }
}

