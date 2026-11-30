#ifndef OPENJ7_INT6_PHASE_COMPARE_C509_H
#define OPENJ7_INT6_PHASE_COMPARE_C509_H

#include "openj7/types.h"

/* Programs the INT6 phase path's unpaged C509 compare channels 6 and 5. */
uint8_t openj7_int6_phase_compare_c509_apply(uint16_t compare_6,
    uint16_t compare_5) OPENJ7_INT6_BANKED_DECL;

#endif
