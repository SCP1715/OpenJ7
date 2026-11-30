#ifndef OPENJ7_INT6_CMU_EVENT_C509_H
#define OPENJ7_INT6_CMU_EVENT_C509_H

#include "openj7/ccu_event_schedule.h"

/* Applies an INT6 event plan to the normal (RMAP=0) C509 CMU channels. */
uint8_t openj7_int6_cmu_event_apply_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_ccu_event_plan) plan)
    OPENJ7_INT6_BANKED_DECL;

#endif
