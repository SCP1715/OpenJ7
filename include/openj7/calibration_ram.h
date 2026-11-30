#ifndef OPENJ7_CALIBRATION_RAM_H
#define OPENJ7_CALIBRATION_RAM_H

#include "openj7/types.h"
#include "openj7/status.h"

#if defined(__SDCC_mcs51)
#define OPENJ7_REENTRANT __reentrant
#else
#define OPENJ7_REENTRANT
#endif

#define OPENJ7_CALIBRATION_RAM_BUDGET 1024U
#define OPENJ7_CALIBRATION_MAX_READ_BYTES 32U
#define OPENJ7_CALIBRATION_MAX_ATOMIC_WRITE_BYTES 4U
#define OPENJ7_CALIBRATION_MAX_WRITE_SEGMENTS 8U
#define OPENJ7_CALIBRATION_MAX_ATOMIC_BATCH_BYTES 32U

typedef uint8_t (*openj7_critical_enter_fn)(void *context) OPENJ7_REENTRANT;
typedef void (*openj7_critical_leave_fn)(void *context, uint8_t state)
    OPENJ7_REENTRANT;

typedef struct openj7_calibration_source_read_request {
    void *context;
    uint32_t address;
    uint8_t *destination;
    uint16_t length;
} openj7_calibration_source_read_request;

typedef uint8_t (*openj7_calibration_source_read_fn)(
    const openj7_calibration_source_read_request *request) OPENJ7_REENTRANT;

typedef struct openj7_calibration_map {
    uint16_t id;
    uint16_t size;
    const uint8_t *nonvolatile_defaults;
    uint32_t nonvolatile_address;
    openj7_calibration_source_read_fn read_nonvolatile;
    void *read_context;
    uint16_t ram_offset;
    uint16_t generation;
    uint8_t captured;
} openj7_calibration_map;

typedef struct openj7_calibration_segment {
    uint16_t offset;
    uint8_t length;
    uint8_t *destination;
} openj7_calibration_segment;

typedef struct openj7_calibration_write_segment {
    uint16_t offset;
    uint8_t length;
    const uint8_t *source;
} openj7_calibration_write_segment;

typedef struct openj7_calibration_bank {
    openj7_calibration_map *maps;
    uint8_t map_count;
    uint8_t *ram_pool;
    uint16_t ram_capacity;
    uint16_t ram_used;
    openj7_critical_enter_fn enter_critical;
    openj7_critical_leave_fn leave_critical;
    void *critical_context;
} openj7_calibration_bank;

/*
 * Maps are catalog metadata; cell bytes are copied only when captured.
 * Caller owns the single RAM pool. Writers are serialized by the command
 * handler. Critical callbacks protect bounded reads/writes and publication;
 * they must restore prior interrupt state rather than blindly enabling IRQs.
 */
openj7_calibration_status openj7_calibration_bank_init(
    openj7_calibration_bank *bank, openj7_calibration_map *maps,
    uint8_t map_count, uint8_t *ram_pool, uint16_t ram_capacity,
    openj7_critical_enter_fn enter_critical,
    openj7_critical_leave_fn leave_critical, void *critical_context);

/* Copies one non-volatile map into the next free region of the RAM pool. */
openj7_calibration_status openj7_calibration_capture(
    openj7_calibration_bank *bank, uint16_t map_id);

/*
 * Captures a startup set after checking its aggregate capacity. If a source
 * read fails, maps newly captured by this call are unpublished and ram_used
 * is restored. Call only while runtime readers/writers are quiescent.
 */
openj7_calibration_status openj7_calibration_capture_many(
    openj7_calibration_bank *bank, const uint16_t *map_ids,
    uint8_t map_count);

/* Reads up to 32 bytes in one critical section and returns the map generation. */
openj7_calibration_status openj7_calibration_readv(
    openj7_calibration_bank *bank, uint16_t map_id,
    const openj7_calibration_segment *segments, uint8_t segment_count,
    uint16_t *generation);

/* Applies one fully received point/value write (1..4 bytes) atomically. */
openj7_calibration_status openj7_calibration_write(
    openj7_calibration_bank *bank, uint16_t map_id, uint16_t offset,
    const uint8_t *payload, uint8_t length, uint16_t *generation);

/* Applies a fully staged, non-overlapping 1..32-byte batch atomically. */
openj7_calibration_status openj7_calibration_writev(
    openj7_calibration_bank *bank, uint16_t map_id,
    const openj7_calibration_write_segment *segments, uint8_t segment_count,
    uint16_t *generation);

#endif
