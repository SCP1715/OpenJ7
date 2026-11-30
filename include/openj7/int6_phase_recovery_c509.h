#ifndef OPENJ7_INT6_PHASE_RECOVERY_C509_H
#define OPENJ7_INT6_PHASE_RECOVERY_C509_H

#include "openj7/types.h"
#include "openj7/int6_phase_recovery.h"

/* Applies the reset model to application state and the corresponding C509 SFRs. */
uint8_t openj7_int6_recover_phase_c509(openj7_int6_phase_state *state);

#endif
