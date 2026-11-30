#include "openj7/timer0_event.h"

uint8_t openj7_timer0_event_plan(uint8_t path_enabled, uint8_t event_index,
    uint8_t start_index, uint8_t stop_index)
{
    uint8_t actions = OPENJ7_TIMER0_EVENT_NONE;

    if (path_enabled == 0U) {
        return actions;
    }

    if (event_index == start_index) {
        actions |= OPENJ7_TIMER0_EVENT_START;
    }
    if (event_index == stop_index) {
        actions |= OPENJ7_TIMER0_EVENT_CAPTURE;
    }

    return actions;
}
