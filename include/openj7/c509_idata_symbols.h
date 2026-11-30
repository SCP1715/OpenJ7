#ifndef OPENJ7_C509_IDATA_SYMBOLS_H
#define OPENJ7_C509_IDATA_SYMBOLS_H

#include "openj7/types.h"

/* Shared live flag byte at IDATA 0x28, used by Timer0 and INT6 paths. */
#if defined(__C51__)
extern volatile unsigned char idata OPENJ7_INT6_FLAGS_BYTE;
#elif defined(__SDCC_mcs51)
extern __idata volatile uint8_t OPENJ7_INT6_FLAGS_BYTE;
#else
#error "C509 IDATA symbols require Keil C51 or SDCC MCS-51"
#endif

uint8_t openj7_c509_idata_read(uint8_t address);
void openj7_c509_idata_write(uint8_t address, uint8_t value);

#endif
