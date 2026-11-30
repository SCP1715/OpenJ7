#include <REG509.H>

#include "openj7/c509_interrupt.h"
#include "openj7/ccu_compare_c509.h"
#include "openj7/c509_idata_symbols.h"
#include "openj7/int6_phase_recovery.h"
#include "openj7/int6_phase_recovery_c509.h"
#include "openj7/int6_knock_sample_c509.h"
#include "openj7/timer0_event_c509.h"

volatile unsigned char openj7_c509_sfr_readback;
volatile unsigned char openj7_c509_int6_seen;
static uint16_t openj7_timer0_capture_probe;
static openj7_int6_phase_state openj7_int6_recovery_probe = {
    4U, 0xFFU, 0x05U, 0x0FU
};
static OPENJ7_XDATA openj7_int6_phase_entry openj7_int6_entry_probe = {
    1U, 0xFFFFU, 0U, 0x0CU, 0U, 1U
};
static OPENJ7_XDATA openj7_int6_phase_entry_result
    openj7_int6_entry_result_probe;
static openj7_int6_knock_sample_result openj7_knock_sample_probe;
volatile unsigned char openj7_int6_recovery_result;

void openj7_c509_int6_probe(void) OPENJ7_INT6_ISR
{
    ++openj7_c509_int6_seen;
}

void main(void)
{
    openj7_c509_idata_write(0x91U,
        openj7_c509_idata_read(0x91U));
    openj7_c509_sfr_readback = P0;
    openj7_int6_recovery_result = openj7_int6_recover_phase(
        &openj7_int6_recovery_probe);
    (void)openj7_int6_recover_phase_c509(&openj7_int6_recovery_probe);
    (void)openj7_int6_phase_entry_select(&openj7_int6_entry_probe,
        &openj7_int6_entry_result_probe);
    (void)openj7_int6_knock_sample_c509(0U, 0U, 0U, 0U, 0U, 0U,
        &openj7_knock_sample_probe);
    openj7_timer0_event_c509_initialize();
    (void)openj7_timer0_event_c509_set_indices(0x12U, 0x1DU);
    (void)openj7_timer0_event_c509_dispatch(0xFFU,
        &openj7_timer0_capture_probe);
    (void)openj7_int6_event_route_c509_dispatch(6U, 0x0100U,
        &openj7_timer0_capture_probe);
    for (;;) {
    }
}
