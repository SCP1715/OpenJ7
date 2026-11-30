#ifndef OPENJ7_C509_INTERRUPT_H
#define OPENJ7_C509_INTERRUPT_H

/* INT6 is vector 13 and the observed handler uses register bank 3. */
#if defined(__C51__)
#define OPENJ7_INT6_ISR interrupt 13 using 3
#elif defined(__SDCC_mcs51)
#define OPENJ7_INT6_ISR __interrupt (13) __using (3)
#define OPENJ7_INT6_NAKED_VECTOR __interrupt (13) __naked
#else
#error "C509 interrupt declarations require Keil C51 or SDCC MCS-51"
#endif

#if defined(__C51__)
#define OPENJ7_INT6_NAKED_VECTOR
#endif

#endif
