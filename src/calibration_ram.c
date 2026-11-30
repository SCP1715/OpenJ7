#include "openj7/calibration_ram.h"

#include <stddef.h>
#include <string.h>

static openj7_calibration_map *find_map(openj7_calibration_bank *bank,
    uint16_t map_id)
{
    uint8_t i;

    for (i = 0U; i < bank->map_count; ++i) {
        if (bank->maps[i].id == map_id) {
            return &bank->maps[i];
        }
    }
    return NULL;
}

openj7_calibration_status openj7_calibration_bank_init(
    openj7_calibration_bank *bank, openj7_calibration_map *maps,
    uint8_t map_count, uint8_t *ram_pool, uint16_t ram_capacity,
    openj7_critical_enter_fn enter_critical,
    openj7_critical_leave_fn leave_critical, void *critical_context)
{
    uint8_t i;
    uint8_t j;

    if (bank == NULL || maps == NULL || map_count == 0U || ram_pool == NULL
        || ram_capacity == 0U || enter_critical == NULL
        || leave_critical == NULL) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    for (i = 0U; i < map_count; ++i) {
        if (maps[i].size == 0U || (maps[i].nonvolatile_defaults == NULL
            && maps[i].read_nonvolatile == NULL)) {
            return OPENJ7_CALIBRATION_INVALID_LAYOUT;
        }
        for (j = 0U; j < i; ++j) {
            if (maps[j].id == maps[i].id) {
                return OPENJ7_CALIBRATION_INVALID_LAYOUT;
            }
        }
    }

    bank->maps = maps;
    bank->map_count = map_count;
    bank->ram_pool = ram_pool;
    bank->ram_capacity = ram_capacity;
    bank->ram_used = 0U;
    bank->enter_critical = enter_critical;
    bank->leave_critical = leave_critical;
    bank->critical_context = critical_context;

    for (i = 0U; i < map_count; ++i) {
        maps[i].ram_offset = 0U;
        maps[i].generation = 0U;
        maps[i].captured = 0U;
    }
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_capture(
    openj7_calibration_bank *bank, uint16_t map_id)
{
    openj7_calibration_map *map;
    uint32_t end;
    uint8_t state;
    openj7_calibration_source_read_request read_request;

    if (bank == NULL || bank->maps == NULL || bank->ram_pool == NULL) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    map = find_map(bank, map_id);
    if (map == NULL) {
        return OPENJ7_CALIBRATION_UNKNOWN_ID;
    }
    if (map->captured != 0U) {
        return OPENJ7_CALIBRATION_OK;
    }

    end = (uint32_t)bank->ram_used + map->size;
    if (end > bank->ram_capacity) {
        return OPENJ7_CALIBRATION_NO_MEMORY;
    }

    if (map->read_nonvolatile != NULL) {
        read_request.context = map->read_context;
        read_request.address = map->nonvolatile_address;
        read_request.destination = bank->ram_pool + bank->ram_used;
        read_request.length = map->size;
        if (map->read_nonvolatile(&read_request) == 0U) {
            return OPENJ7_CALIBRATION_SOURCE_READ_FAILED;
        }
    }
    else {
        memcpy(bank->ram_pool + bank->ram_used, map->nonvolatile_defaults,
            map->size);
    }
    state = bank->enter_critical(bank->critical_context);
    map->ram_offset = bank->ram_used;
    map->generation = 0U;
    map->captured = 1U;
    bank->ram_used = (uint16_t)end;
    bank->leave_critical(bank->critical_context, state);
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_capture_many(
    openj7_calibration_bank *bank, const uint16_t *map_ids,
    uint8_t map_count)
{
    uint16_t original_used;
    uint32_t required_bytes;
    uint8_t i;
    uint8_t j;
    openj7_calibration_status status;

    if (bank == NULL || bank->maps == NULL || bank->ram_pool == NULL
        || map_ids == NULL || map_count == 0U) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }

    original_used = bank->ram_used;
    required_bytes = original_used;
    for (i = 0U; i < map_count; ++i) {
        openj7_calibration_map *map = find_map(bank, map_ids[i]);

        if (map == NULL) {
            return OPENJ7_CALIBRATION_UNKNOWN_ID;
        }
        for (j = 0U; j < i; ++j) {
            if (map_ids[j] == map_ids[i]) {
                return OPENJ7_CALIBRATION_INVALID_LAYOUT;
            }
        }
        if (map->captured == 0U) {
            required_bytes += map->size;
        }
    }
    if (required_bytes > bank->ram_capacity) {
        return OPENJ7_CALIBRATION_NO_MEMORY;
    }

    for (i = 0U; i < map_count; ++i) {
        status = openj7_calibration_capture(bank, map_ids[i]);
        if (status != OPENJ7_CALIBRATION_OK) {
            uint8_t state = bank->enter_critical(bank->critical_context);

            for (j = 0U; j < bank->map_count; ++j) {
                openj7_calibration_map *map = &bank->maps[j];

                if (map->captured != 0U
                    && map->ram_offset >= original_used) {
                    map->captured = 0U;
                    map->generation = 0U;
                    map->ram_offset = 0U;
                }
            }
            bank->ram_used = original_used;
            bank->leave_critical(bank->critical_context, state);
            return status;
        }
    }
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_readv(
    openj7_calibration_bank *bank, uint16_t map_id,
    const openj7_calibration_segment *segments, uint8_t segment_count,
    uint16_t *generation)
{
    openj7_calibration_map *map;
    uint16_t total_bytes = 0U;
    uint8_t i;
    uint8_t state;
    const uint8_t *source;

    if (bank == NULL || bank->maps == NULL || segments == NULL
        || segment_count == 0U || generation == NULL) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    map = find_map(bank, map_id);
    if (map == NULL) {
        return OPENJ7_CALIBRATION_UNKNOWN_ID;
    }

    for (i = 0U; i < segment_count; ++i) {
        uint32_t end = (uint32_t)segments[i].offset + segments[i].length;
        if (segments[i].length == 0U || segments[i].destination == NULL
            || end > map->size) {
            return OPENJ7_CALIBRATION_OUT_OF_RANGE;
        }
        total_bytes = (uint16_t)(total_bytes + segments[i].length);
    }
    if (total_bytes > OPENJ7_CALIBRATION_MAX_READ_BYTES) {
        return OPENJ7_CALIBRATION_OUT_OF_RANGE;
    }

    state = bank->enter_critical(bank->critical_context);
    if (map->captured == 0U) {
        bank->leave_critical(bank->critical_context, state);
        return OPENJ7_CALIBRATION_NOT_CAPTURED;
    }
    source = bank->ram_pool + map->ram_offset;
    *generation = map->generation;
    for (i = 0U; i < segment_count; ++i) {
        memcpy(segments[i].destination, source + segments[i].offset,
            segments[i].length);
    }
    bank->leave_critical(bank->critical_context, state);
    return OPENJ7_CALIBRATION_OK;
}

openj7_calibration_status openj7_calibration_write(
    openj7_calibration_bank *bank, uint16_t map_id, uint16_t offset,
    const uint8_t *payload, uint8_t length, uint16_t *generation)
{
    openj7_calibration_write_segment segment;

    if (bank == NULL || bank->maps == NULL || payload == NULL
        || generation == NULL || length == 0U) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    if (length > OPENJ7_CALIBRATION_MAX_ATOMIC_WRITE_BYTES) {
        return OPENJ7_CALIBRATION_OUT_OF_RANGE;
    }
    segment.offset = offset;
    segment.length = length;
    segment.source = payload;
    return openj7_calibration_writev(bank, map_id, &segment, 1U,
        generation);
}

openj7_calibration_status openj7_calibration_writev(
    openj7_calibration_bank *bank, uint16_t map_id,
    const openj7_calibration_write_segment *segments, uint8_t segment_count,
    uint16_t *generation)
{
    openj7_calibration_map *map;
    uint16_t total_bytes = 0U;
    uint8_t i;
    uint8_t state;

    if (bank == NULL || bank->maps == NULL || segments == NULL
        || generation == NULL || segment_count == 0U
        || segment_count > OPENJ7_CALIBRATION_MAX_WRITE_SEGMENTS) {
        return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
    }
    map = find_map(bank, map_id);
    if (map == NULL) {
        return OPENJ7_CALIBRATION_UNKNOWN_ID;
    }

    for (i = 0U; i < segment_count; ++i) {
        uint32_t end = (uint32_t)segments[i].offset + segments[i].length;
        uint8_t prior;

        if (segments[i].source == NULL || segments[i].length == 0U) {
            return OPENJ7_CALIBRATION_INVALID_ARGUMENT;
        }
        if (end > map->size) {
            return OPENJ7_CALIBRATION_OUT_OF_RANGE;
        }
        total_bytes = (uint16_t)(total_bytes + segments[i].length);
        if (total_bytes > OPENJ7_CALIBRATION_MAX_ATOMIC_BATCH_BYTES) {
            return OPENJ7_CALIBRATION_OUT_OF_RANGE;
        }
        for (prior = 0U; prior < i; ++prior) {
            uint32_t prior_end =
                (uint32_t)segments[prior].offset + segments[prior].length;
            if ((uint32_t)segments[i].offset < prior_end
                && (uint32_t)segments[prior].offset < end) {
                return OPENJ7_CALIBRATION_INVALID_LAYOUT;
            }
        }
    }

    state = bank->enter_critical(bank->critical_context);
    if (map->captured == 0U) {
        bank->leave_critical(bank->critical_context, state);
        return OPENJ7_CALIBRATION_NOT_CAPTURED;
    }
    for (i = 0U; i < segment_count; ++i) {
        memcpy(bank->ram_pool + map->ram_offset + segments[i].offset,
            segments[i].source, segments[i].length);
    }
    map->generation = (uint16_t)(map->generation + 1U);
    *generation = map->generation;
    bank->leave_critical(bank->critical_context, state);
    return OPENJ7_CALIBRATION_OK;
}
