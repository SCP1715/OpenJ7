#include "calibration.h"

#include <stdio.h>

static uint8_t reference_sample(Calibration_Map_Ptr map, uint8_t x,
    uint8_t y)
{
    uint8_t x_index = (uint8_t)(x >> 4);
    uint8_t y_index = (uint8_t)(y >> 4);
    uint8_t x_fraction = (uint8_t)(x & 0x0Fu);
    uint8_t y_fraction = (uint8_t)(y & 0x0Fu);
    uint16_t base = (uint16_t)y_index * 16u + x_index;
    uint32_t weighted = (uint32_t)map[base]
        * (16u - x_fraction) * (16u - y_fraction);

    if (x_fraction != 0u) {
        weighted += (uint32_t)map[base + 1u]
            * x_fraction * (16u - y_fraction);
    }
    if (y_fraction != 0u) {
        weighted += (uint32_t)map[base + 16u]
            * (16u - x_fraction) * y_fraction;
    }
    if (x_fraction != 0u && y_fraction != 0u) {
        weighted += (uint32_t)map[base + 17u]
            * x_fraction * y_fraction;
    }

    return (uint8_t)(weighted >> 8);
}

int main(void)
{
    Calibration_Map_Ptr maps[3] = {
        (Calibration_Map_Ptr)Map_Ignition_Throttle_16x16,
        (Calibration_Map_Ptr)Map_Ignition_Pressure_16x16,
        (Calibration_Map_Ptr)Map_Ignition_Emergency_16x16
    };
    const char *names[3] = {"throttle", "pressure", "emergency"};
    uint32_t valid_count = 0u;
    uint32_t invalid_count = 0u;
    uint8_t map_index;

    for (map_index = 0u; map_index < 3u; ++map_index) {
        uint16_t x;
        uint16_t y;
        uint8_t minimum = 0xFFu;
        uint8_t maximum = 0u;

        for (x = 0u; x < 256u; ++x) {
            for (y = 0u; y < 256u; ++y) {
                uint8_t actual = 0xA5u;
                uint8_t expected_valid =
                    (uint8_t)(x <= 0xF0u && y <= 0xF0u);
                uint8_t valid = Calibration_Map16_Sample(maps[map_index],
                    (uint8_t)x, (uint8_t)y, &actual);

                if (valid != expected_valid) {
                    fprintf(stderr,
                        "%s validity mismatch at %02x,%02x\n",
                        names[map_index], x, y);
                    return 1;
                }
                if (expected_valid != 0u) {
                    uint8_t expected = reference_sample(maps[map_index],
                        (uint8_t)x, (uint8_t)y);

                    if (actual != expected) {
                        fprintf(stderr,
                            "%s mismatch at %02x,%02x: %u != %u\n",
                            names[map_index], x, y, actual, expected);
                        return 2;
                    }
                    if (actual < minimum) {
                        minimum = actual;
                    }
                    if (actual > maximum) {
                        maximum = actual;
                    }
                    ++valid_count;
                } else {
                    if (actual != 0xA5u) {
                        fprintf(stderr,
                            "%s changed output for invalid %02x,%02x\n",
                            names[map_index], x, y);
                        return 3;
                    }
                    ++invalid_count;
                }
            }
        }

        printf("%s: 58,081 valid points; raw range %u..%u; "
            "invalid edges rejected\n", names[map_index], minimum,
            maximum);
    }

    if (valid_count != 174243u || invalid_count != 22365u) {
        fprintf(stderr, "unexpected domain counts: %u valid, %u invalid\n",
            valid_count, invalid_count);
        return 4;
    }

    printf("PASS: %u valid map samples; %u invalid coordinates rejected\n",
        valid_count, invalid_count);
    return 0;
}
