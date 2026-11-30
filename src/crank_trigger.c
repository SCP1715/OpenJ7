#include "openj7/crank_trigger.h"

#define OPENJ7_CRANK_MIN_GAP_RATIO_Q8 320U
#define OPENJ7_CRANK_MAX_GAP_RATIO_Q8 2048U

static uint8_t is_gap_interval(const openj7_crank_trigger *trigger,
    uint16_t interval)
{
    uint32_t whole = trigger->nominal_interval_q8 >> 8;
    uint32_t fraction = trigger->nominal_interval_q8 & 0xFFU;
    uint32_t threshold_q8 = whole * trigger->config.minimum_gap_ratio_q8
        + ((fraction * trigger->config.minimum_gap_ratio_q8) >> 8);

    return (uint8_t)(((uint32_t)interval << 8) >= threshold_q8);
}

static void update_nominal_interval(openj7_crank_trigger *trigger,
    uint16_t interval)
{
    uint32_t sample_q8 = (uint32_t)interval << 8;

    if (sample_q8 > trigger->nominal_interval_q8) {
        trigger->nominal_interval_q8 +=
            (sample_q8 - trigger->nominal_interval_q8) >> 2;
    } else {
        trigger->nominal_interval_q8 -=
            (trigger->nominal_interval_q8 - sample_q8) >> 2;
    }
}

openj7_crank_trigger_status openj7_crank_trigger_profile_config(
    openj7_crank_wheel_profile profile, uint16_t minimum_gap_ratio_q8,
    openj7_crank_trigger_config *config)
{
    if (config == 0
        || minimum_gap_ratio_q8 < OPENJ7_CRANK_MIN_GAP_RATIO_Q8
        || minimum_gap_ratio_q8 > OPENJ7_CRANK_MAX_GAP_RATIO_Q8) {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }

    if (profile == OPENJ7_CRANK_WHEEL_60_2) {
        config->slots_per_revolution = 60U;
        config->missing_teeth = 2U;
    } else if (profile == OPENJ7_CRANK_WHEEL_36_1) {
        config->slots_per_revolution = 36U;
        config->missing_teeth = 1U;
    } else {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }
    config->minimum_gap_ratio_q8 = minimum_gap_ratio_q8;
    return OPENJ7_CRANK_TRIGGER_CONFIGURED;
}

openj7_crank_trigger_status openj7_crank_trigger_init(
    openj7_crank_trigger *trigger,
    const openj7_crank_trigger_config *config)
{
    uint16_t physical_teeth;

    if (trigger == 0 || config == 0) {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }
    if (config->slots_per_revolution < 3U
        || config->missing_teeth == 0U
        || config->missing_teeth >= config->slots_per_revolution) {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }
    physical_teeth = (uint16_t)config->slots_per_revolution
        - config->missing_teeth;
    if (physical_teeth < 2U
        || config->minimum_gap_ratio_q8 < OPENJ7_CRANK_MIN_GAP_RATIO_Q8
        || config->minimum_gap_ratio_q8 > OPENJ7_CRANK_MAX_GAP_RATIO_Q8) {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }

    trigger->config = *config;
    trigger->nominal_interval_q8 = 0U;
    trigger->last_timestamp = 0U;
    trigger->edges_after_gap = 0U;
    trigger->tooth_slot_index = 0U;
    trigger->initialized = 0U;
    trigger->gap_candidate = 0U;
    trigger->synchronized = 0U;
    return OPENJ7_CRANK_TRIGGER_NEED_BASELINE;
}

openj7_crank_trigger_status openj7_crank_trigger_feed(
    openj7_crank_trigger *trigger, uint16_t timestamp)
{
    uint16_t interval;
    uint8_t gap;
    uint8_t physical_teeth;

    if (trigger == 0) {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }
    if (trigger->initialized == 0U) {
        trigger->last_timestamp = timestamp;
        trigger->initialized = 1U;
        return OPENJ7_CRANK_TRIGGER_NEED_BASELINE;
    }

    interval = (uint16_t)(timestamp - trigger->last_timestamp);
    trigger->last_timestamp = timestamp;
    if (interval == 0U) {
        trigger->gap_candidate = 0U;
        trigger->synchronized = 0U;
        trigger->tooth_slot_index = 0U;
        trigger->nominal_interval_q8 = 0U;
        return OPENJ7_CRANK_TRIGGER_INVALID_INTERVAL;
    }
    if (trigger->nominal_interval_q8 == 0U) {
        trigger->nominal_interval_q8 = (uint32_t)interval << 8;
        return OPENJ7_CRANK_TRIGGER_NEED_BASELINE;
    }

    gap = is_gap_interval(trigger, interval);
    physical_teeth = (uint8_t)(trigger->config.slots_per_revolution
        - trigger->config.missing_teeth);
    if (gap != 0U) {
        if (trigger->gap_candidate != 0U
            && (uint16_t)trigger->edges_after_gap + 1U == physical_teeth) {
            uint8_t was_synchronized = trigger->synchronized;

            trigger->gap_candidate = 1U;
            trigger->edges_after_gap = 0U;
            trigger->synchronized = 1U;
            /* Slot zero is the first physical tooth after the missing gap. */
            trigger->tooth_slot_index = 0U;
            return was_synchronized != 0U
                ? OPENJ7_CRANK_TRIGGER_SYNCED
                : OPENJ7_CRANK_TRIGGER_SYNC_ACQUIRED;
        }

        trigger->gap_candidate = 1U;
        trigger->edges_after_gap = 0U;
        if (trigger->synchronized != 0U) {
            trigger->synchronized = 0U;
            trigger->tooth_slot_index = 0U;
            return OPENJ7_CRANK_TRIGGER_SYNC_LOST;
        }
        return OPENJ7_CRANK_TRIGGER_UNSYNCED;
    }

    update_nominal_interval(trigger, interval);
    if (trigger->gap_candidate != 0U) {
        ++trigger->edges_after_gap;
        if (trigger->synchronized != 0U) {
            ++trigger->tooth_slot_index;
            if (trigger->tooth_slot_index
                >= trigger->config.slots_per_revolution) {
                trigger->tooth_slot_index = 0U;
            }
        }
        if ((uint16_t)trigger->edges_after_gap >= physical_teeth) {
            trigger->gap_candidate = 0U;
            trigger->edges_after_gap = 0U;
            if (trigger->synchronized != 0U) {
                trigger->synchronized = 0U;
                trigger->tooth_slot_index = 0U;
                return OPENJ7_CRANK_TRIGGER_SYNC_LOST;
            }
        }
    }
    return trigger->synchronized != 0U
        ? OPENJ7_CRANK_TRIGGER_SYNCED : OPENJ7_CRANK_TRIGGER_UNSYNCED;
}

openj7_crank_trigger_status openj7_crank_trigger_get_tooth_slot(
    const openj7_crank_trigger *trigger, uint8_t *tooth_slot_index)
{
    if (trigger == 0 || tooth_slot_index == 0) {
        return OPENJ7_CRANK_TRIGGER_INVALID_ARGUMENT;
    }
    if (trigger->synchronized == 0U) {
        return OPENJ7_CRANK_TRIGGER_UNSYNCED;
    }
    *tooth_slot_index = trigger->tooth_slot_index;
    return OPENJ7_CRANK_TRIGGER_SYNCED;
}
