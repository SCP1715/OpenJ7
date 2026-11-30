#include "openj7/ccu_event_schedule.h"

#include <assert.h>

int main(void)
{
    const uint8_t event_indices[4] = {0x21U, 0x32U, 0x43U, 0x54U};
    const uint8_t fractions[4] = {0x80U, 0x40U, 0x20U, 0x10U};
    const uint8_t aliases[4] = {7U, 7U, 7U, 7U};
    openj7_ccu_event_plan plan;

    assert(openj7_ccu_event_plan_build(0x21U, event_indices, 0U, 1U,
        0U, 0U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 1U);
    assert(plan.actions[0].write_count == 2U);
    assert(plan.actions[0].writes[0].channel == 4U);
    assert(plan.actions[0].writes[1].channel == 7U);
    assert(plan.actions[0].writes[0].compare_value == 0x2234U);
    assert(plan.actions[0].writes[1].compare_value == 0x2234U);
    assert(plan.actions[0].port4_set_mask == 0U
        && plan.actions[0].port4_clear_mask == 0U);

    assert(openj7_ccu_event_plan_build(0x21U, event_indices, 3U, 0U,
        0U, 1U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 1U && plan.actions[0].write_count == 1U);
    assert(plan.actions[0].writes[0].channel == 4U);
    assert(plan.actions[0].port4_clear_mask == OPENJ7_CCU_EVENT_P4_4);
    assert(openj7_ccu_event_plan_build(0x21U, event_indices, 1U, 0U,
        0U, 1U, 0U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.actions[0].write_count == 1U
        && plan.actions[0].writes[0].channel == 7U);
    assert(plan.actions[0].port4_clear_mask == OPENJ7_CCU_EVENT_P4_7);
    assert(openj7_ccu_event_plan_build(0x21U, event_indices, 0U, 0U,
        0U, 0U, 0U, 0U, fractions, &plan) == 1U);
    assert(plan.action_count == 0U);

    assert(openj7_ccu_event_plan_build(0x32U, event_indices, 0U, 0U,
        0U, 0U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 1U && plan.actions[0].write_count == 2U);
    assert(plan.actions[0].writes[0].channel == 4U
        && plan.actions[0].writes[1].channel == 7U);
    assert(plan.actions[0].writes[0].compare_value == 0x191AU);
    assert(plan.actions[0].port4_set_mask == (OPENJ7_CCU_EVENT_P4_4
        | OPENJ7_CCU_EVENT_P4_7));
    assert(openj7_ccu_event_plan_build(0x32U, event_indices, 3U, 0U,
        1U, 1U, 0U, 0U, fractions, &plan) == 1U);
    assert(plan.action_count == 0U);

    assert(openj7_ccu_event_plan_build(0x43U, event_indices, 0U, 0U,
        0U, 1U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 1U && plan.actions[0].write_count == 1U);
    assert(plan.actions[0].writes[0].channel == 6U);
    assert(plan.actions[0].writes[0].compare_value == 0x148DU);
    assert(plan.actions[0].port4_clear_mask == OPENJ7_CCU_EVENT_P4_6);
    assert(openj7_ccu_event_plan_build(0x43U, event_indices, 2U, 0U,
        0U, 0U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.actions[0].write_count == 1U
        && plan.actions[0].writes[0].channel == 5U);
    assert(plan.actions[0].port4_clear_mask == 0U);
    assert(openj7_ccu_event_plan_build(0x43U, event_indices, 2U, 1U,
        0U, 1U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 1U && plan.actions[0].write_count == 1U);
    assert(plan.actions[0].writes[0].channel == 5U);
    assert(plan.actions[0].port4_clear_mask == OPENJ7_CCU_EVENT_P4_5);
    assert(openj7_ccu_event_plan_build(0x43U, event_indices, 0U, 1U,
        0U, 0U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 0U);
    assert(openj7_ccu_event_plan_build(0x43U, event_indices, 3U, 1U,
        0U, 1U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 0U);

    assert(openj7_ccu_event_plan_build(0x54U, event_indices, 0U, 0U,
        0U, 0U, 0x1000U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 1U && plan.actions[0].write_count == 2U);
    assert(plan.actions[0].writes[0].channel == 6U
        && plan.actions[0].writes[1].channel == 5U);
    assert(plan.actions[0].writes[0].compare_value == 0x1246U);
    assert(plan.actions[0].port4_set_mask == (OPENJ7_CCU_EVENT_P4_6
        | OPENJ7_CCU_EVENT_P4_5));
    assert(openj7_ccu_event_plan_build(0x54U, event_indices, 0U, 0U,
        1U, 0U, 0U, 0U, fractions, &plan) == 1U);
    assert(plan.action_count == 0U);

    assert(openj7_ccu_event_plan_build(7U, aliases, 0U, 1U, 0U, 1U,
        0U, 0x1234U, fractions, &plan) == 1U);
    assert(plan.action_count == 3U);
    assert(plan.actions[0].writes[0].channel == 4U);
    assert(plan.actions[1].writes[0].channel == 4U
        && plan.actions[1].port4_set_mask != 0U);
    assert(plan.actions[2].writes[0].channel == 6U
        && plan.actions[2].port4_set_mask != 0U);

    assert(openj7_ccu_event_plan_build(0x21U, 0, 0U, 0U, 0U, 0U,
        0U, 0U, fractions, &plan) == 0U);
    assert(openj7_ccu_event_plan_build(0x21U, event_indices, 0U, 0U,
        0U, 0U, 0U, 0U, 0, &plan) == 0U);
    assert(openj7_ccu_event_plan_build(0x21U, event_indices, 0U, 0U,
        0U, 0U, 0U, 0U, fractions, 0) == 0U);

    return 0;
}
