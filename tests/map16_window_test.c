#include "openj7/map16_window.h"

#include <assert.h>

int main(void)
{
    for (unsigned int offset = 0U; offset <= 0xFFU; ++offset) {
        uint8_t dpl = (uint8_t)(0x32U + offset);
        uint16_t expected = (uint16_t)(0xFE00U | dpl);
        assert(openj7_map16_window_address((uint8_t)offset)
            == expected);
    }
    assert(openj7_map16_window_address(0U) == 0xFE32U);
    assert(openj7_map16_window_address(0xCDU) == 0xFEFFU);
    assert(openj7_map16_window_address(0xCEU) == 0xFE00U);
    assert(openj7_map16_window_address(0xFFU) == 0xFE31U);
    return 0;
}
