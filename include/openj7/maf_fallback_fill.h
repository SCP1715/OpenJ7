#ifndef OPENJ7_MAF_FALLBACK_FILL_H
#define OPENJ7_MAF_FALLBACK_FILL_H

#include <stdint.h>

/* Повторяет расчёт F82E по карте аварийного наполнения и температурным
 * множителям из code_1864; результат остаётся в байтовой шкале ASM. */
uint16_t openj7_maf_fallback_fill(uint8_t surface,
    uint8_t coolant_coefficient, uint8_t idle_coefficient,
    uint8_t idle_active);

#endif
