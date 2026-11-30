#include "openj7/c509_code_read.h"

#include <assert.h>

int main(void)
{
    const uint16_t offsets[2] = { 0U, 1U };
    uint8_t values[2] = { 0xA5U, 0x5AU };
    uint8_t captured[3] = { 0x11U, 0x22U, 0x33U };
    openj7_calibration_source_read_request request = {
        0, 0x1000UL, captured, (uint16_t)sizeof(captured)
    };
    openj7_calibration_source_read_request invalid_request = {
        0, 0xFFFFUL, captured, 2U
    };

    assert(openj7_c509_code_read_cells(0, 0x9000U, offsets, 2U, values)
        == 0U);
    assert(values[0] == 0xA5U && values[1] == 0x5AU);
    assert(openj7_c509_code_read_source(&request) == 0U);
    assert(captured[0] == 0x11U && captured[1] == 0x22U
        && captured[2] == 0x33U);
    assert(openj7_c509_code_read_source(&invalid_request) == 0U);
    assert(captured[0] == 0x11U && captured[1] == 0x22U
        && captured[2] == 0x33U);
    return 0;
}
