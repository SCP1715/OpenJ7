#include "openj7/maf_fallback_fill.h"

#include <assert.h>
#include <stdint.h>

static uint16_t asm_reference(uint8_t surface, uint8_t coolant_coefficient,
    uint8_t idle_coefficient, uint8_t idle_active)
{
    uint16_t product = (uint16_t)surface * coolant_coefficient;

    if (idle_active == 0u) {
        return (uint16_t)(product / 8u);
    }

    product = (uint16_t)(((uint32_t)product * idle_coefficient) >> 8);
    return (uint16_t)(product / 4u);
}

int main(void)
{
    uint32_t surface;
    uint32_t coolant;
    uint32_t idle;
    uint8_t idle_active;

    assert(openj7_maf_fallback_fill(0x29u, 0x80u, 0xBCu, 0u) == 656u);
    assert(openj7_maf_fallback_fill(0x29u, 0x80u, 0xBCu, 1u) == 963u);
    assert(openj7_maf_fallback_fill(0xFFu, 0xFFu, 0xFFu, 0u)
        == 8128u);
    assert(openj7_maf_fallback_fill(0xFFu, 0xFFu, 0xFFu, 1u)
        == 16192u);

    for (surface = 0u; surface <= 0xFFu; ++surface) {
        for (coolant = 0u; coolant <= 0xFFu; ++coolant) {
            for (idle = 0u; idle <= 0xFFu; ++idle) {
                for (idle_active = 0u; idle_active <= 1u; ++idle_active) {
                    uint16_t actual = openj7_maf_fallback_fill(
                        (uint8_t)surface, (uint8_t)coolant,
                        (uint8_t)idle, idle_active);
                    assert(actual == asm_reference((uint8_t)surface,
                        (uint8_t)coolant, (uint8_t)idle, idle_active));
                }
            }
        }
    }
    return 0;
}
