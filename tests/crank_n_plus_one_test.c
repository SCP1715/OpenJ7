#include "openj7/crank_n_plus_one.h"

#include <assert.h>

#define NORMAL_TEETH 36U
#define NORMAL_INTERVAL 1000U

static openj7_crank_n_plus_one_status emit_revolution(
    openj7_crank_n_plus_one *trigger, uint16_t *timestamp,
    uint16_t normal_interval)
{
    uint8_t tooth;

    for (tooth = 1U; tooth < NORMAL_TEETH; ++tooth) {
        *timestamp = (uint16_t)(*timestamp + normal_interval);
        (void)openj7_crank_n_plus_one_feed(trigger, *timestamp);
    }
    *timestamp = (uint16_t)(*timestamp + normal_interval / 2U);
    (void)openj7_crank_n_plus_one_feed(trigger, *timestamp);
    *timestamp = (uint16_t)(*timestamp + normal_interval / 2U);
    return openj7_crank_n_plus_one_feed(trigger, *timestamp);
}

static void acquires_36_plus_1_after_a_verified_cycle(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;
    uint16_t timestamp = 65000U;
    uint8_t tooth;
    uint8_t slot = 255U;

    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(config.normal_teeth_per_revolution == NORMAL_TEETH);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(emit_revolution(&trigger, &timestamp, NORMAL_INTERVAL)
        == OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED);
    assert(emit_revolution(&trigger, &timestamp, NORMAL_INTERVAL)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED);
    assert(openj7_crank_n_plus_one_get_tooth_slot(&trigger, &slot)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(slot == 0U);

    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(openj7_crank_n_plus_one_get_tooth_slot(&trigger, &slot)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(slot == 1U);

    for (tooth = 2U; tooth < NORMAL_TEETH; ++tooth) {
        timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
        (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    }
    assert(openj7_crank_n_plus_one_get_tooth_slot(&trigger, &slot)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(slot == NORMAL_TEETH - 1U);
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(openj7_crank_n_plus_one_get_tooth_slot(&trigger, &slot)
        == OPENJ7_CRANK_N_PLUS_ONE_NO_SLOT);
    assert(slot == 0U);
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(openj7_crank_n_plus_one_get_tooth_slot(&trigger, &slot)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
    assert(slot == 0U);
    assert(emit_revolution(&trigger, &timestamp, 1050U)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNCED);
}

static void loses_sync_when_a_normal_edge_is_missing(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;
    uint16_t timestamp = 0U;
    uint8_t tooth;
    uint8_t slot;

    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(emit_revolution(&trigger, &timestamp, NORMAL_INTERVAL)
        == OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED);
    assert(emit_revolution(&trigger, &timestamp, NORMAL_INTERVAL)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED);

    for (tooth = 1U; tooth < NORMAL_TEETH - 1U; ++tooth) {
        timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
        (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    }
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL + NORMAL_INTERVAL / 2U);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNC_LOST);
    assert(openj7_crank_n_plus_one_get_tooth_slot(&trigger, &slot)
        == OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED);
}

static void bootstraps_when_capture_starts_at_the_extra_tooth(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;
    uint16_t timestamp = 32000U;
    uint8_t tooth;

    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);

    /* First samples are the two half-intervals around the extra tooth. */
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    for (tooth = 0U; tooth < 4U; ++tooth) {
        timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
        (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    }
    assert(trigger.nominal_interval_q8
        == ((uint32_t)NORMAL_INTERVAL << 8));

    for (tooth = 5U; tooth < NORMAL_TEETH; ++tooth) {
        timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
        (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    }
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED);
    for (tooth = 1U; tooth < NORMAL_TEETH; ++tooth) {
        timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
        (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    }
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL / 2U);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED);
}

static void handles_large_timer_intervals_without_q8_overflow(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;
    uint16_t timestamp = 0U;

    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(emit_revolution(&trigger, &timestamp, 50000U)
        == OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED);
    assert(emit_revolution(&trigger, &timestamp, 50000U)
        == OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED);
}

static void bootstraps_through_one_long_idle_interval(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;
    uint16_t timestamp = 12000U;
    uint8_t interval_index;
    uint8_t cycle;

    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);

    timestamp = (uint16_t)(timestamp + 50000U);
    (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    for (interval_index = 0U; interval_index < 3U; ++interval_index) {
        timestamp = (uint16_t)(timestamp + NORMAL_INTERVAL);
        (void)openj7_crank_n_plus_one_feed(&trigger, timestamp);
    }
    assert(trigger.nominal_interval_q8
        == ((uint32_t)NORMAL_INTERVAL << 8));

    for (cycle = 0U; cycle < 3U && trigger.synchronized == 0U; ++cycle) {
        (void)emit_revolution(&trigger, &timestamp, NORMAL_INTERVAL);
    }
    assert(trigger.synchronized != 0U);
}

static void tracks_slow_speed_ramp_without_false_reference(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;
    uint16_t timestamp = 62000U;
    uint16_t interval = 800U;
    uint8_t cycle;

    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, timestamp)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);

    for (cycle = 0U; cycle < 40U; ++cycle) {
        openj7_crank_n_plus_one_status expected;
        openj7_crank_n_plus_one_status status;

        if (cycle == 0U) {
            expected = OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED;
        } else if (cycle == 1U) {
            expected = OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED;
        } else {
            expected = OPENJ7_CRANK_N_PLUS_ONE_SYNCED;
        }
        status = emit_revolution(&trigger, &timestamp, interval);
        assert(status == expected);
        interval = cycle < 19U ? (uint16_t)(interval + 10U)
            : (uint16_t)(interval - 10U);
    }
}

static void rejects_invalid_configuration_and_interval(void)
{
    openj7_crank_n_plus_one trigger;
    openj7_crank_n_plus_one_config config;

    assert(openj7_crank_n_plus_one_configure(3U, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT);
    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, 0)
        == OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT);
    assert(openj7_crank_n_plus_one_configure(NORMAL_TEETH, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED);
    assert(openj7_crank_n_plus_one_init(&trigger, &config)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, 100U)
        == OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE);
    assert(openj7_crank_n_plus_one_feed(&trigger, 100U)
        == OPENJ7_CRANK_N_PLUS_ONE_INVALID_INTERVAL);
    assert(trigger.synchronized == 0U);
}

int main(void)
{
    acquires_36_plus_1_after_a_verified_cycle();
    loses_sync_when_a_normal_edge_is_missing();
    bootstraps_when_capture_starts_at_the_extra_tooth();
    handles_large_timer_intervals_without_q8_overflow();
    bootstraps_through_one_long_idle_interval();
    tracks_slow_speed_ramp_without_false_reference();
    rejects_invalid_configuration_and_interval();
    return 0;
}
