#include "../src/eeprom_24lc04.c"

/* Проверяется настоящий naked-helper, а не подменённый I2C транспорт. */
static uint8_t delay_preserves_registers(void) __naked
{
    __asm
        mov r0,#0xA0
        mov r1,#0xA1
        mov r2,#0xA2
        mov r3,#0xA3
        mov r4,#0xA4
        mov r5,#0xA5
        mov r6,#0xA6
        mov r7,#0xA7
        lcall _eeprom24_delay
        cjne r0,#0xA0,001$
        cjne r1,#0xA1,001$
        cjne r2,#0xA2,001$
        cjne r3,#0xA3,001$
        cjne r4,#0xA4,001$
        cjne r5,#0xA5,001$
        cjne r6,#0xA6,001$
        cjne r7,#0xA7,001$
        mov dpl,#1
        ret
    001$:
        mov dpl,#0
        ret
    __endasm;
}

int main(void)
{
    return delay_preserves_registers() != 0u ? 0 : 1;
}
