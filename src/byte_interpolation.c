#include "openj7/byte_interpolation.h"

uint8_t openj7_interpolate_byte_pair(uint8_t lower, uint8_t upper,
    uint8_t fraction)
{
    if (upper >= lower) {
        uint16_t product = (uint16_t)(upper - lower) * fraction;
        uint16_t rounded = (uint16_t)(product + 0x80U);
        return (uint8_t)(lower + (uint8_t)(rounded >> 8));
    }
    else {
        uint16_t product = (uint16_t)(lower - upper) * fraction;
        return (uint8_t)(lower - (uint8_t)(product >> 8));
    }
}

uint8_t openj7_interpolate_byte_pair_floor(uint8_t lower, uint8_t upper,
    uint8_t fraction)
{
    uint16_t weighted_sum = (uint16_t)lower * (uint16_t)(256U - fraction)
        + (uint16_t)upper * fraction;
    return (uint8_t)(weighted_sum >> 8);
}
