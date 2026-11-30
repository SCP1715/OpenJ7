#ifndef OPENJ7_CALIBRATION_RAM_C509_H
#define OPENJ7_CALIBRATION_RAM_C509_H

#include "openj7/calibration_ram.h"

/*
 * Binds the calibration bank to 1 KiB of the C509-L internal XRAM at
 * 0xF400..0xF7FF. Call during reset initialization: it enables internal XRAM
 * via SYSCON before the bank is used. The firmware memory map must reserve
 * this range.
 */
openj7_calibration_status openj7_calibration_ram_c509_init(
    openj7_calibration_bank *bank, openj7_calibration_map *maps,
    uint8_t map_count);

#endif
