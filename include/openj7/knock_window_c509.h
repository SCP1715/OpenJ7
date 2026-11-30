#ifndef OPENJ7_KNOCK_WINDOW_C509_H
#define OPENJ7_KNOCK_WINDOW_C509_H

#include "openj7/knock_window.h"

/* Applies acquired table bytes and publishes Timer0's start/stop indices. */
uint8_t openj7_knock_window_initialize_values_c509(uint8_t raw_start,
    uint8_t raw_stop);

/* Reads the observed tables from the currently selected code-space bank. */
uint8_t openj7_knock_window_initialize_code_c509(uint8_t table_index);

#endif
