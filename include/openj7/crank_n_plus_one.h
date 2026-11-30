#ifndef OPENJ7_CRANK_N_PLUS_ONE_H
#define OPENJ7_CRANK_N_PLUS_ONE_H

#include "openj7/types.h"

#define OPENJ7_CRANK_N_PLUS_ONE_BOOTSTRAP_INTERVALS 4U

typedef enum openj7_crank_n_plus_one_status {
    OPENJ7_CRANK_N_PLUS_ONE_INVALID_ARGUMENT = 0,
    OPENJ7_CRANK_N_PLUS_ONE_CONFIGURED,
    OPENJ7_CRANK_N_PLUS_ONE_NEED_BASELINE,
    OPENJ7_CRANK_N_PLUS_ONE_UNSYNCED,
    OPENJ7_CRANK_N_PLUS_ONE_SYNC_ACQUIRED,
    OPENJ7_CRANK_N_PLUS_ONE_SYNCED,
    OPENJ7_CRANK_N_PLUS_ONE_SYNC_LOST,
    OPENJ7_CRANK_N_PLUS_ONE_INVALID_INTERVAL,
    OPENJ7_CRANK_N_PLUS_ONE_NO_SLOT
} openj7_crank_n_plus_one_status;

typedef struct openj7_crank_n_plus_one_config {
    uint8_t normal_teeth_per_revolution;
} openj7_crank_n_plus_one_config;

typedef struct openj7_crank_n_plus_one {
    openj7_crank_n_plus_one_config config;
    /* Nominal regular-tooth period in Q8.8 timer ticks. */
    uint32_t nominal_interval_q8;
    uint16_t last_timestamp;
    uint16_t bootstrap_samples[
        OPENJ7_CRANK_N_PLUS_ONE_BOOTSTRAP_INTERVALS];
    uint8_t bootstrap_intervals;
    uint8_t tooth_intervals_since_marker;
    uint8_t tooth_slot_index;
    uint8_t initialized;
    /* Short edge pair is regular-to-extra, then extra-to-regular. */
    uint8_t first_short_seen;
    /* Set at normal tooth zero after the midpoint extra tooth. */
    uint8_t marker_seen;
    uint8_t candidate_cycle_valid;
    uint8_t synchronized;
    uint8_t latest_edge_has_slot;
} openj7_crank_n_plus_one;

/* Configure an N-normal-tooth wheel with one extra midpoint tooth. */
openj7_crank_n_plus_one_status openj7_crank_n_plus_one_configure(
    uint8_t normal_teeth_per_revolution,
    openj7_crank_n_plus_one_config *config);

openj7_crank_n_plus_one_status openj7_crank_n_plus_one_init(
    openj7_crank_n_plus_one *trigger,
    const openj7_crank_n_plus_one_config *config);

/* Timestamp units come from the timer owner; one wrap may occur per edge. */
openj7_crank_n_plus_one_status openj7_crank_n_plus_one_feed(
    openj7_crank_n_plus_one *trigger, uint16_t timestamp);

/* Slot zero is the normal tooth immediately following the extra tooth.
 * Returns NO_SLOT while the latest synchronized edge is the extra tooth and
 * clears the output slot on NO_SLOT or UNSYNCED. */
openj7_crank_n_plus_one_status openj7_crank_n_plus_one_get_tooth_slot(
    const openj7_crank_n_plus_one *trigger, uint8_t *tooth_slot_index);

#endif
