#ifndef OPENJ7_TIMER0_EVENT_H
#define OPENJ7_TIMER0_EVENT_H

#include "openj7/types.h"

enum {
    OPENJ7_TIMER0_EVENT_NONE = 0U,
    OPENJ7_TIMER0_EVENT_START = 1U,
    OPENJ7_TIMER0_EVENT_CAPTURE = 2U
};

/* Plans actions from explicit enable and event-index inputs. */
uint8_t openj7_timer0_event_plan(uint8_t path_enabled, uint8_t event_index,
    uint8_t start_index, uint8_t stop_index);

#endif
