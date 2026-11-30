#ifndef OPENJ7_INT6_COMMON_STATE_C509_H
#define OPENJ7_INT6_COMMON_STATE_C509_H

#include "openj7/int6_common_state.h"

/* Runs the common-state transform and applies its observed Timer0 start. */
uint8_t openj7_int6_common_state_step_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_common_state) input,
    OPENJ7_XDATA_POINTER(openj7_int6_common_state) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
