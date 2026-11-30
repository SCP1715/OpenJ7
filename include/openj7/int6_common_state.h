#ifndef OPENJ7_INT6_COMMON_STATE_H
#define OPENJ7_INT6_COMMON_STATE_H

#include "openj7/types.h"

typedef struct openj7_int6_common_state {
    uint8_t r5;
    uint8_t r7;
    uint8_t flags_26;
    uint8_t flags_28;
    uint8_t timer_control;
    uint8_t ram_30;
    uint8_t ram_31;
    uint8_t ram_32;
    uint8_t ram_33;
    uint8_t ram_34;
    uint8_t ram_35;
    uint8_t ram_3C;
    uint8_t ram_3D;
    uint8_t ram_3E;
    uint8_t ram_3F;
    uint8_t ram_40;
    uint8_t ram_41;
    uint8_t ram_56;
    uint8_t ram_7F;
} openj7_int6_common_state;

/* Models the common INT6 path from 0x02B4 through the 0x02F6 branch. */
uint8_t openj7_int6_common_state_step(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_common_state) input,
    OPENJ7_XDATA_POINTER(openj7_int6_common_state) result)
    OPENJ7_INT6_BANKED_DECL;

#endif
