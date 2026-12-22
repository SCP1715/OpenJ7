#include "openj7/maf_fallback_fill.h"

uint16_t openj7_maf_fallback_fill(uint8_t surface,
    uint8_t coolant_coefficient, uint8_t idle_coefficient,
    uint8_t idle_active)
{
    uint16_t temperature_product =
        (uint16_t)surface * coolant_coefficient;
    uint16_t high_product;
    uint16_t low_product;

    if (idle_active == 0u) {
        return (uint16_t)(temperature_product >> 3);
    }

    /* Разбиение сохраняет младшие биты и точный сдвиг на 10 без long. */
    high_product = (uint16_t)(temperature_product >> 8) * idle_coefficient;
    low_product = (uint16_t)(uint8_t)temperature_product * idle_coefficient;
    /* Старшее слово после >>8 не превышает 255³ / 256.
     * Два последовательных сдвига сохраняют точное деление на 1024. */
    return (uint16_t)((high_product + (low_product >> 8)) >> 2);
}
