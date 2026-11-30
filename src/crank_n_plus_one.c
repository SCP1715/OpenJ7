#include "openj7/crank_n_plus_one.h"

#define OPENJ7_N_PLUS_ONE_MIN_TEETH 4U

static uint8_t is_short_interval(const openj7_crank_n_plus_one *trigger,
    uint16_t interval)
{
    uint32_t threshold_q8 = trigger->nominal_interval_q8
        - (trigger->nominal_interval_q8 >> 2);

    return (uint8_t)(((uint32_t)interval << 8) < threshold_q8);
}

static void update_nominal_interval(openj7_crank_n_plus_one *trigger,
    uint16_t interval)
{
    uint32_t sample_q8 = (uint32_t)interval << 8;

    if (sample_q8 > trigger->nominal_interval_q8) {
        trigger->nominal_interval_q8 = sample_q8;
    } else {
        trigger->nominal_interval_q8 -=
            (trigger->nominal_interval_q8 - sample_q8) >> 2;
    }
}

static void finish_bootstrap(openj7_crank_n_plus_one *trigger)
{
    uint16_t sorted[OPENJ7_CRANK_N_PLUS_ONE_BOOTSTRAP_INTERVALS];
    uint8_t i;

    for (i = 0U; i < OPENJ7_CRANK_N_PLUS_ONE_BOOTSTRAP_INTERVALS; ++i) {
        uint8_t position = i;

        sorted[i] = trigger->bootstrap_samples[i];
        while (position > 0U && sorted[position]
            < sorted[(uint8_t)(position - 1U)]) {
            uint16_t temporary = sorted[position];

            sorted[position] = sorted[(uint8_t)(position - 1U)];
            sorted[(uint8_t)(position - 1U)] = temporary;
            --position;
        }
    }

    /* The upper median tolerates one idle-gap or split-tooth outlier. */
    trigger->nominal_interval_q8 = (uint32_t)sorted[2] << 8;
}

openj7_crank_n_plus_one_status openj7_crank_n_plus_one_configure(
    uint8_t normal_teeth_per_revolution,
    openj7_crank_n_plus_one_config *config)
{
    if (config == 0 || normal_teeth_per_revolution < OPENJ7_N_PLUS_ONE_MIN_TEETH) {
        return OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT;
    }

    config->normal_teeth_per_revolution = normal_teeth_per_revolution;
    return OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED;
}

openj7_crank_n_plus_one_status openj7_crank_n_plus_one_init(
    openj7_crank_n_plus_one *trigger,
    const openj7_crank_n_plus_one_config *config)
{
    if (trigger == 0 || config == 0
        || config->normal_teeth_per_revolution < OPENJ7_N_PLUS_ONE_MIN_TEETH) {
        return OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT;
    }

    trigger->config = *config;
    trigger->nominal_interval_q8 = 0U;
    trigger->last_timestamp = 0U;
    trigger->bootstrap_intervals = 0U;
    trigger->tooth_intervals_since_marker = 0U;
    trigger->tooth_slot_index = 0U;
    trigger->initialized = 0U;
    trigger->first_short_seen = 0U;
    trigger->marker_seen = 0U;
    trigger->candidate_cycle_valid = 0U;
    trigger->synchronized = 0U;
    trigger->latest_edge_has_slot = 0U;
    return OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE;
}

openj7_crank_n_plus_one_status openj7_crank_n_plus_one_feed(
    openj7_crank_n_plus_one *trigger, uint16_t timestamp)
{
    uint16_t interval;
    uint8_t short_interval;
    uint8_t sync_lost = 0U;
    uint8_t expected_intervals;

    if (trigger == 0) {
        return OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT;
    }
    if (trigger->initialized == 0U) {
        trigger->last_timestamp = timestamp;
        trigger->initialized = 1U;
        trigger->latest_edge_has_slot = 0U;
        return OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE;
    }

    interval = (uint16_t)(timestamp - trigger->last_timestamp);
    trigger->last_timestamp = timestamp;
    if (interval == 0U) {
        trigger->nominal_interval_q8 = 0U;
        trigger->bootstrap_intervals = 0U;
        trigger->tooth_intervals_since_marker = 0U;
        trigger->tooth_slot_index = 0U;
        trigger->first_short_seen = 0U;
        trigger->marker_seen = 0U;
        trigger->candidate_cycle_valid = 0U;
        trigger->synchronized = 0U;
        trigger->latest_edge_has_slot = 0U;
        return OPENJ7_CRANK_N_PLUS_ONE_INVALID_INTERVAL;
    }

    if (trigger->bootstrap_intervals
        < OPENJ7_CRANK_N_PLUS_ONE_BOOTSTRAP_INTERVALS) {
        trigger->bootstrap_samples[trigger->bootstrap_intervals] = interval;
        ++trigger->bootstrap_intervals;
        if (trigger->bootstrap_intervals
            == OPENJ7_CRANK_N_PLUS_ONE_BOOTSTRAP_INTERVALS) {
            finish_bootstrap(trigger);
        }
        trigger->latest_edge_has_slot = 0U;
        return OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE;
    }

    /* An N+1 marker is the two half-period edges around the extra tooth. */
    short_interval = is_short_interval(trigger, interval);
    expected_intervals = (uint8_t)(trigger->config.normal_teeth_per_revolution
        - 1U);

    if (short_interval == 0U
        && ((uint32_t)interval << 8)
            > (trigger->nominal_interval_q8
                + (trigger->nominal_interval_q8 >> 2))) {
        uint8_t was_synchronized = trigger->synchronized;

        trigger->marker_seen = 0U;
        trigger->first_short_seen = 0U;
        trigger->candidate_cycle_valid = 0U;
        trigger->tooth_intervals_since_marker = 0U;
        trigger->tooth_slot_index = 0U;
        trigger->synchronized = 0U;
        trigger->latest_edge_has_slot = 0U;
        return was_synchronized != 0U
            ? OPENJ7_CRANK_N_PLUS_ONE_SYNC_LOST
            : OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED;
    }

    if (short_interval != 0U) {
        if (trigger->first_short_seen == 0U) {
            /* Check tooth count when regular-to-extra is observed. */
            trigger->candidate_cycle_valid = (uint8_t)(
                trigger->marker_seen != 0U
                && trigger->tooth_intervals_since_marker == expected_intervals);
            if (trigger->synchronized != 0U
                && trigger->candidate_cycle_valid == 0U) {
                trigger->synchronized = 0U;
                trigger->tooth_slot_index = 0U;
                sync_lost = 1U;
            }
            trigger->latest_edge_has_slot = 0U;
            trigger->first_short_seen = 1U;
            return sync_lost != 0U ? OPENJ7_CRANK_N_PLUS_ONE_SYNC_LOST
                : (trigger->synchronized != 0U
                    ? OPENJ7_CRANK_N_PLUS_ONE_SYNCED
                    : OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED);
        }

        trigger->first_short_seen = 0U;
        /* This edge is the regular tooth zero after the extra tooth. */
        trigger->marker_seen = 1U;
        trigger->tooth_intervals_since_marker = 0U;
        trigger->tooth_slot_index = 0U;
        trigger->latest_edge_has_slot = (uint8_t)(
            trigger->candidate_cycle_valid != 0U
            && trigger->synchronized != 0U);
        if (trigger->candidate_cycle_valid != 0U) {
            uint8_t was_synchronized = trigger->synchronized;

            trigger->synchronized = 1U;
            trigger->candidate_cycle_valid = 0U;
            trigger->latest_edge_has_slot = 1U;
            return was_synchronized != 0U
                ? OPENJ7_CRANK_N_PLUS_ONE_SYNCED
                : OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED;
        }
        trigger->candidate_cycle_valid = 0U;
        trigger->latest_edge_has_slot = 0U;
        return trigger->synchronized != 0U
            ? OPENJ7_CRANK_N_PLUS_ONE_SYNCED
            : OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED;
    }

    update_nominal_interval(trigger, interval);
    if (trigger->first_short_seen != 0U) {
        trigger->first_short_seen = 0U;
        trigger->candidate_cycle_valid = 0U;
        trigger->marker_seen = 0U;
        trigger->tooth_intervals_since_marker = 0U;
        trigger->latest_edge_has_slot = 0U;
        if (trigger->synchronized != 0U) {
            trigger->synchronized = 0U;
            trigger->tooth_slot_index = 0U;
            return OPENJ7_CRANK_N_PLUS_ONE_SYNC_LOST;
        }
    } else if (trigger->marker_seen != 0U) {
        ++trigger->tooth_intervals_since_marker;
        if (trigger->synchronized != 0U) {
            ++trigger->tooth_slot_index;
            if (trigger->tooth_slot_index
                >= trigger->config.normal_teeth_per_revolution) {
                trigger->tooth_slot_index = 0U;
            }
        }
        if (trigger->tooth_intervals_since_marker > expected_intervals) {
            trigger->marker_seen = 0U;
            trigger->tooth_intervals_since_marker = 0U;
            if (trigger->synchronized != 0U) {
                trigger->synchronized = 0U;
                trigger->tooth_slot_index = 0U;
                return OPENJ7_CRANK_N_PLUS_ONE_SYNC_LOST;
            }
        }
        trigger->latest_edge_has_slot = trigger->synchronized;
    } else {
        trigger->latest_edge_has_slot = 0U;
    }

    return trigger->synchronized != 0U
        ? OPENJ7_CRANK_N_PLUS_ONE_SYNCED
        : OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED;
}

openj7_crank_n_plus_one_status openj7_crank_n_plus_one_get_tooth_slot(
    const openj7_crank_n_plus_one *trigger, uint8_t *tooth_slot_index)
{
    if (trigger == 0 || tooth_slot_index == 0) {
        return OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT;
    }
    *tooth_slot_index = 0U;
    if (trigger->synchronized == 0U) {
        return OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED;
    }
    if (trigger->latest_edge_has_slot == 0U) {
        return OPENJ7_CRANK_N_PLUS_ONE_NO_SLOT;
    }
    *tooth_slot_index = trigger->tooth_slot_index;
    return OPENJ7_CRANK_N_PLUS_ONE_SYNCED;
}
