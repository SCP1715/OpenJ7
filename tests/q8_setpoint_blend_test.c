#include "openj7/q8_setpoint_blend.h"

#include <assert.h>
#include <stdint.h>

int main(void)
{
    assert(openj7_blend_capped_q8(10U, 20U, 100U, 128U,
        0x1400U) == 0x1900U);
    assert(openj7_blend_capped_q8(30U, 0U, 20U, 128U,
        0U) == 0x0A00U);
    assert(openj7_blend_capped_q8(200U, 100U, 255U, 128U,
        0U) == 0x1600U);
    assert(openj7_blend_capped_q8(250U, 100U, 50U, 255U,
        0xFFFFU) == 13005U);
    assert(openj7_blend_capped_q8(120U, 80U, 255U, 0U,
        0xA55AU) == 0U);
    assert(openj7_blend_capped_q8(1U, 0U, 255U, 255U,
        0x1234U) == 0x0111U);

    for (unsigned int target = 0U; target <= 0xFFU; ++target) {
        for (unsigned int scale = 0U; scale <= 0xFFU; ++scale) {
            uint8_t inverse_scale = (uint8_t)(0U - scale);
            uint32_t retained = ((uint32_t)0xA55AU * inverse_scale) >> 8;
            uint32_t target_part = target * scale;
            uint16_t expected = (uint16_t)(retained + target_part);
            assert(openj7_blend_capped_q8((uint8_t)target, 0U, 0xFFU,
                (uint8_t)scale, 0xA55AU) == expected);
        }
    }
    return 0;
}
