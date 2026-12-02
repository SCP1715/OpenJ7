#include "openj7/maf_fallback_fill.h"

uint16_t openj7_maf_fallback_fill(uint8_t surface,
    uint8_t coolant_coefficient, uint8_t idle_coefficient,
    uint8_t idle_active)
{
    uint16_t temperature_product =
        (uint16_t)surface * coolant_coefficient;
    uint16_t high_product;
    uint16_t low_product;
    uint16_t remainder;
    uint16_t result;

    if (idle_active == 0u) {
        return (uint16_t)(temperature_product >> 3);
    }

    /* Разбиение сохраняет младшие биты и точный сдвиг на 10 без long. */
    high_product = (uint16_t)(temperature_product >> 8) * idle_coefficient;
    low_product = (uint16_t)(uint8_t)temperature_product * idle_coefficient;
    remainder = (uint16_t)(((high_product & 0x03u) << 8)
        + (low_product & 0x03FFu));
    result = (uint16_t)((high_product >> 2) + (low_product >> 10)
        + (remainder >> 10));
    return result;
}
