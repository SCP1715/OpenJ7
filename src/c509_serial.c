#include "openj7/c509_serial.h"

#include <REG509.H>

uint8_t openj7_c509_serial_configure(uint16_t reload_value)
{
    if (reload_value > 0x03FFU) {
        return 0U;
    }

    ES0 = 0;
    S0CON = 0x40U;
    PCON = (unsigned char)(PCON | 0x80U);
    ADCON0 = 0xC0U;
    PRSC = (unsigned char)(PRSC | 0x40U);
    S0RELL = (unsigned char)reload_value;
    S0RELH = (unsigned char)((reload_value >> 8) & 0x03U);
    REN0 = 1;
    TI0 = 1;
    return 1U;
}

void openj7_c509_serial_enable_interrupts(void)
{
    ES0 = 1;
}
