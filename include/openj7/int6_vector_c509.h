#ifndef OPENJ7_INT6_VECTOR_C509_H
#define OPENJ7_INT6_VECTOR_C509_H

#include "openj7/int6_runtime_context.h"
#include "openj7/c509_interrupt.h"

#if defined(__C51__)
extern openj7_int6_runtime_context xdata openj7_int6_live_context_c509;
#elif defined(__SDCC_mcs51)
extern __xdata __at (0xFB00) openj7_int6_runtime_context
    openj7_int6_live_context_c509;
#else
#error "C509 INT6 vector requires Keil C51 or SDCC MCS-51"
#endif

/* Call after code-bank selection and before enabling INT6/EAL. */
uint8_t openj7_int6_vector_initialize_c509(
    OPENJ7_XDATA_CONST_POINTER(openj7_int6_event_runtime_input) initial_state,
    uint16_t knock_adc_poll_budget, uint8_t hardware_5,
    uint8_t capture_window_limit);

/* Bank-2 dispatch boundary snapshots/publishes bank-3 R4:R7 explicitly. */
void openj7_int6_vector_dispatch_c509(void) OPENJ7_INT6_BANKED_DECL;
void openj7_int6_vector_isr_c509(void) OPENJ7_INT6_NAKED_VECTOR;

#endif
