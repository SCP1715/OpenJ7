#include "openj7/ccu_event_value.h"

#if defined(__SDCC)
uint16_t openj7_ccu_event_compare_value(uint16_t base_count,
    uint16_t event_interval, uint8_t event_fraction) __naked
{
    (void)base_count;
    (void)event_interval;
    (void)event_fraction;
    __asm
        ; Первый аргумент возвращается в DPL:DPH; остальные лежат в стеке.
        mov     r6,dpl
        mov     r7,dph
        mov     a,sp
        add     a,#0xfd
        mov     r0,a
        mov     a,@r0
        add     a,acc
        mov     r2,a
        inc     r0
        mov     a,@r0
        rlc     a
        mov     r3,a
        dec     r0
        dec     r0
        mov     b,@r0
        mov     a,r2
        mul     ab
        mov     r4,b
        mov     b,@r0
        mov     a,r3
        mul     ab
        add     a,r4
        mov     r4,a
        mov     a,b
        addc    a,#0
        mov     r5,a
        mov     a,r4
        add     a,r6
        mov     dpl,a
        mov     a,r5
        addc    a,r7
        mov     dph,a
        ret
    __endasm;
}
#else
uint16_t openj7_ccu_event_compare_value(uint16_t base_count,
    uint16_t event_interval, uint8_t event_fraction)
{
    uint16_t doubled_interval = (uint16_t)(event_interval << 1);
    uint8_t interval_low = (uint8_t)doubled_interval;
    uint8_t interval_high = (uint8_t)(doubled_interval >> 8);
    uint16_t low_product = (uint16_t)interval_low * event_fraction;
    uint16_t high_product = (uint16_t)interval_high * event_fraction;
    uint16_t scaled_interval = (uint16_t)((low_product >> 8)
        + high_product);

    return (uint16_t)(base_count + scaled_interval);
}
#endif
