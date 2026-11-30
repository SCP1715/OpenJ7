#ifndef OPENJ7_SPARK_TRIM_H
#define OPENJ7_SPARK_TRIM_H

#include "openj7/types.h"

/* Applies the requested byte difference unless an inhibit condition is set.
 * Returns one when the result is written; otherwise leaves it unchanged.
 */
uint8_t spark_trim_apply_if_enabled(uint8_t inhibit,
    uint8_t state_flags, uint8_t selected_value, uint8_t reference_value,
    uint8_t *result);

#endif
