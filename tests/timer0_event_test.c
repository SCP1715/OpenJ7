#include "openj7/timer0_event.h"

#include <assert.h>

int main(void)
{
    assert(openj7_timer0_event_plan(0U, 4U, 4U, 7U)
        == OPENJ7_TIMER0_EVENT_NONE);
    assert(openj7_timer0_event_plan(1U, 3U, 4U, 7U)
        == OPENJ7_TIMER0_EVENT_NONE);
    assert(openj7_timer0_event_plan(1U, 4U, 4U, 7U)
        == OPENJ7_TIMER0_EVENT_START);
    assert(openj7_timer0_event_plan(1U, 7U, 4U, 7U)
        == OPENJ7_TIMER0_EVENT_CAPTURE);
    assert(openj7_timer0_event_plan(1U, 4U, 4U, 4U)
        == (OPENJ7_TIMER0_EVENT_START | OPENJ7_TIMER0_EVENT_CAPTURE));
    return 0;
}
