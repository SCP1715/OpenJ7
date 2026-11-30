#include "openj7/crank_trigger.h"

#include <assert.h>

#define GAP_RATIO_Q8 384U

static openj7_crank_trigger_config make_config(uint8_t slots,
    uint8_t missing)
{
    openj7_crank_trigger_config config;

    config.slots_per_revolution = slots;
    config.missing_teeth = missing;
    config.minimum_gap_ratio_q8 = GAP_RATIO_Q8;
    return config;
}

static openj7_crank_trigger_status emit_revolution(
    openj7_crank_trigger *trigger, uint16_t *timestamp,
    uint16_t normal_interval, uint8_t physical_teeth)
{
    uint8_t i;
    openj7_crank_trigger_status status = OPENJ7_CRANK_TRIGGER_UNSYNCED;

    for (i = 1U; i < physical_teeth; ++i) {
        *timestamp = (uint16_t)(*timestamp + normal_interval);
        status = openj7_crank_trigger_feed(trigger, *timestamp);
    }
    *timestamp = (uint16_t)(*timestamp
        + (uint16_t)(normal_interval
            * (trigger->config.missing_teeth + 1U)));
    return openj7_crank_trigger_feed(trigger, *timestamp);
}

static void synchronizes_missing_tooth_profiles_across_timer_wrap(void)
{
    static const uint8_t slots[] = {60U, 36U};
    static const uint8_t missing[] = {2U, 1U};
    openj7_crank_trigger trigger;
    openj7_crank_trigger_config config;
    uint16_t timestamp;
    uint8_t i;

    for (i = 0U; i < 2U; ++i) {
        config = make_config(slots[i], missing[i]);
        assert(openj7_crank_trigger_init(&trigger, &config)
            == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
        timestamp = 65500U;
        assert(openj7_crank_trigger_feed(&trigger, timestamp)
            == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
        timestamp = (uint16_t)(timestamp + 100U);
        assert(openj7_crank_trigger_feed(&trigger, timestamp)
            == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
        assert(emit_revolution(&trigger, &timestamp, 100U,
                (uint8_t)(slots[i] - missing[i]))
            == OPENJ7_CRANK_TRIGGER_UNSYNCED);
        assert(emit_revolution(&trigger, &timestamp, 100U,
                (uint8_t)(slots[i] - missing[i]))
            == OPENJ7_CRANK_TRIGGER_SYNC_ACQUIRED);
        assert(trigger.synchronized == 1U);
        {
            uint8_t slot = 255U;
            assert(openj7_crank_trigger_get_tooth_slot(&trigger, &slot)
                == OPENJ7_CRANK_TRIGGER_SYNCED);
            assert(slot == 0U);
        }
        assert(emit_revolution(&trigger, &timestamp, 105U,
                (uint8_t)(slots[i] - missing[i]))
            == OPENJ7_CRANK_TRIGGER_SYNCED);
        {
            uint8_t slot = 255U;
            assert(openj7_crank_trigger_get_tooth_slot(&trigger, &slot)
                == OPENJ7_CRANK_TRIGGER_SYNCED);
            assert(slot == 0U);
        }
        if (i == 0U) {
            uint8_t edge;
            openj7_crank_trigger_status status =
                OPENJ7_CRANK_TRIGGER_SYNCED;

            timestamp = (uint16_t)(timestamp + 105U);
            status = openj7_crank_trigger_feed(&trigger, timestamp);
            assert(status == OPENJ7_CRANK_TRIGGER_SYNCED);
            {
                uint8_t slot = 0U;
                assert(openj7_crank_trigger_get_tooth_slot(&trigger, &slot)
                    == OPENJ7_CRANK_TRIGGER_SYNCED);
                assert(slot == 1U);
            }
            for (edge = 1U; edge < 58U; ++edge) {
                timestamp = (uint16_t)(timestamp + 105U);
                status = openj7_crank_trigger_feed(&trigger, timestamp);
            }
            assert(status == OPENJ7_CRANK_TRIGGER_SYNC_LOST);
            assert(trigger.synchronized == 0U);
            assert(openj7_crank_trigger_get_tooth_slot(&trigger,
                    &edge) == OPENJ7_CRANK_TRIGGER_UNSYNCED);
        }
    }
}

static void rejects_bad_configuration_and_recovers_from_invalid_interval(void)
{
    openj7_crank_trigger trigger;
    openj7_crank_trigger_config config = make_config(60U, 2U);
    uint8_t tooth_slot = 123U;

    assert(openj7_crank_trigger_init(NULL, &config)
        == OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT);
    config.missing_teeth = 0U;
    assert(openj7_crank_trigger_init(&trigger, &config)
        == OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT);
    config = make_config(60U, 60U);
    assert(openj7_crank_trigger_init(&trigger, &config)
        == OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT);
    config = make_config(60U, 2U);
    assert(openj7_crank_trigger_init(&trigger, &config)
        == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
    assert(openj7_crank_trigger_get_tooth_slot(&trigger, &tooth_slot)
        == OPENJ7_CRANK_TRIGGER_UNSYNCED);
    assert(tooth_slot == 123U);
    assert(openj7_crank_trigger_feed(&trigger, 10U)
        == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
    assert(openj7_crank_trigger_feed(&trigger, 10U)
        == OPENJ7_CRANK_TRIGGER_INVALID_INTERVAL);
    assert(trigger.synchronized == 0U);
}

static void keeps_wheel_profiles_explicit_and_separate(void)
{
    openj7_crank_trigger_config config = {0U, 0U, 0U};

    assert(openj7_crank_trigger_profile_config(OPENJ7_CRANK_WHEEL_60_2,
            GAP_RATIO_Q8, &config) == OPENJ7_CRANK_TRIGGER_CONFIGURED);
    assert(config.slots_per_revolution == 60U
        && config.missing_teeth == 2U);
    assert(openj7_crank_trigger_profile_config(OPENJ7_CRANK_WHEEL_36_1,
            GAP_RATIO_Q8, &config) == OPENJ7_CRANK_TRIGGER_CONFIGURED);
    assert(config.slots_per_revolution == 36U
        && config.missing_teeth == 1U);
    assert(openj7_crank_trigger_profile_config(
            (openj7_crank_wheel_profile)3, GAP_RATIO_Q8, &config)
        == OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT);
    assert(openj7_crank_trigger_profile_config(OPENJ7_CRANK_WHEEL_60_2,
            0U, &config) == OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT);
}

static void requires_a_complete_gap_to_gap_cycle_before_sync(void)
{
    openj7_crank_trigger trigger;
    openj7_crank_trigger_config config = make_config(60U, 2U);
    uint16_t timestamp = 0U;

    assert(openj7_crank_trigger_init(&trigger, &config)
        == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
    assert(openj7_crank_trigger_feed(&trigger, timestamp)
        == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
    timestamp = 100U;
    assert(openj7_crank_trigger_feed(&trigger, timestamp)
        == OPENJ7_CRANK_TRIGGER_NEED_BASELINE);
    timestamp = 400U;
    assert(openj7_crank_trigger_feed(&trigger, timestamp)
        == OPENJ7_CRANK_TRIGGER_UNSYNCED);
    timestamp = 500U;
    assert(openj7_crank_trigger_feed(&trigger, timestamp)
        == OPENJ7_CRANK_TRIGGER_UNSYNCED);
    timestamp = 800U;
    assert(openj7_crank_trigger_feed(&trigger, timestamp)
        == OPENJ7_CRANK_TRIGGER_UNSYNCED);
    assert(emit_revolution(&trigger, &timestamp, 100U, 58U)
        == OPENJ7_CRANK_TRIGGER_SYNC_ACQUIRED);
}

int main(void)
{
    synchronizes_missing_tooth_profiles_across_timer_wrap();
    rejects_bad_configuration_and_recovers_from_invalid_interval();
    requires_a_complete_gap_to_gap_cycle_before_sync();
    keeps_wheel_profiles_explicit_and_separate();
    return 0;
}
