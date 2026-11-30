#ifndef OPENJ7_SERIAL_C509_H
#define OPENJ7_SERIAL_C509_H

#include "openj7/types.h"

/* Programs C509 UART baud/mode registers; does not enable serial interrupts. */
uint8_t openj7_c509_serial_configure(uint16_t reload_value);

/* Call only after the serial interrupt vector and handlers are installed. */
void openj7_c509_serial_enable_interrupts(void);

#endif
