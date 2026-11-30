#ifndef OPENJ7_CCU_COMPARE_C509_H
#define OPENJ7_CCU_COMPARE_C509_H

#include "openj7/types.h"
#include "openj7/ccu_event_schedule.h"

/* Programs one of the C509 CC1 channels used by the reference INT6 ISR. */
uint8_t openj7_ccu_compare_c509_program(uint8_t channel, uint16_t value);

/* Applies only the compare writes from a validated event-plan. */
uint8_t openj7_ccu_compare_c509_apply_plan(
    const openj7_ccu_event_plan *plan);

#endif
