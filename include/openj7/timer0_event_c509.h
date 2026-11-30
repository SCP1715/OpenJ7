#ifndef OPENJ7_TIMER0_EVENT_C509_H
#define OPENJ7_TIMER0_EVENT_C509_H

#include "openj7/types.h"

#define OPENJ7_INT6_ROUTE_ERROR 0U
#define OPENJ7_INT6_ROUTE_TIMER0 1U
#define OPENJ7_INT6_ROUTE_P1_5_KNOCK 2U

/* Sets the reference-observed 16-bit external-counter / timer modes. */
void openj7_timer0_event_c509_initialize(void);

/* Publishes normalized start/stop event indices to IDATA 0x4C/0x72. */
uint8_t openj7_timer0_event_c509_set_indices(uint8_t start_index,
    uint8_t stop_index);

/*
 * Applies the RAM_28.7-clear Timer0 actions and saves capture IDATA 0x74/75.
 * The caller must configure Timer0's mode and external T0 input beforehand.
 */
uint8_t openj7_timer0_event_c509(uint8_t path_enabled,
    uint8_t event_index, uint8_t start_index, uint8_t stop_index,
    uint16_t *captured_count);

/* Applies Timer0 start/stop checks using bytes 0x4C/0x72. */
uint8_t openj7_timer0_event_c509_dispatch(uint8_t event_index,
    uint16_t *captured_count);

/* Routes one event using RAM_28.7: Timer0 path, or P1.5 plus knock ADC. */
uint8_t openj7_int6_event_route_c509_dispatch(uint8_t event_index,
    uint16_t adc_poll_budget, uint16_t *captured_count)
    OPENJ7_INT6_BANKED_DECL;

#endif
