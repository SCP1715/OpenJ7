#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define OPENJ7_XDATA
#define SENSOR_AVERAGE_WINDOW 32u

/* Заголовок создаётся из текущих тел функций, чтобы тест проверял production-код. */
#include "rom_optimization_functions.h"

static int check_steps(void)
{
    int32_t difference;
    unsigned coefficient;

    for (difference = -32768; difference <= 32767; ++difference) {
        for (coefficient = 0; coefficient < 256; ++coefficient) {
            int32_t product = difference * (int32_t)coefficient;
            int32_t q7 = product < 0 ? -((-product + 127) / 128) : product / 128;
            int32_t q8 = product < 0 ? -((-product + 255) / 256) : product / 256;

            if ((uint16_t)idle_signed_q7_step((int16_t)difference,
                    (uint8_t)coefficient) != (uint16_t)q7
                || Calibration_Signed_Q8_Step((int16_t)difference,
                    (uint8_t)coefficient) != q8) {
                printf("signed step mismatch: %ld, %u\n", (long)difference, coefficient);
                return 1;
            }
        }
    }
    puts("Q7/Q8: PASS (16777216 input pairs per function)");
    return 0;
}

static int check_crc(void)
{
    unsigned crc;
    unsigned value;

    for (crc = 0; crc < 65536u; ++crc) {
        for (value = 0; value < 256u; ++value) {
            uint16_t expected = (uint16_t)(crc ^ (value << 8));
            unsigned bit;
            for (bit = 0; bit < 8; ++bit) {
                expected = (uint16_t)((expected << 1)
                    ^ ((expected & 0x8000u) != 0u ? 0x1021u : 0u));
            }
            if (eeprom_store_crc_step((uint16_t)crc, (uint8_t)value) != expected) {
                printf("CRC mismatch: %u, %u\n", crc, value);
                return 1;
            }
        }
    }
    puts("CRC16: PASS (16777216 input pairs)");
    return 0;
}

static int check_average(void)
{
    unsigned pattern;
    uint32_t seed = 0x12345678u;

    for (pattern = 0; pattern < 8; ++pattern) {
        Sensor_Average_State state;
        uint8_t history[32];
        unsigned iteration;
        memset(&state, 0, sizeof(state));
        memset(history, 0, sizeof(history));
        for (iteration = 0; iteration < 65536u; ++iteration) {
            unsigned count = iteration < 32u ? iteration + 1u : 32u;
            unsigned sum = 0u;
            unsigned index;
            uint8_t sample;
            uint8_t actual;

            seed = seed * 1664525u + 1013904223u;
            switch (pattern) {
            case 0: sample = 0u; break;
            case 1: sample = 255u; break;
            case 2: sample = (uint8_t)iteration; break;
            case 3: sample = (iteration & 1u) != 0u ? 255u : 0u; break;
            case 4: sample = (iteration & 31u) == 0u ? 255u : 0u; break;
            case 5: sample = iteration < 32u ? 0u : 255u; break;
            case 6: sample = iteration < 32u ? 255u : 0u; break;
            default: sample = (uint8_t)(seed >> 24); break;
            }
            history[iteration & 31u] = sample;
            for (index = 0u; index < count; ++index) {
                sum += history[index];
            }
            state.pending_sample = sample;
            actual = average_32(&state);
            if (actual != (sum + count / 2u) / count
                || state.sum != sum || state.count != count
                || state.position != ((iteration + 1u) & 31u)
                || memcmp(state.samples, history, sizeof(history)) != 0) {
                printf("average mismatch: pattern %u, sample %u\n", pattern, iteration);
                return 1;
            }
        }
    }
    puts("average32: PASS (524288 updates, warm-up and repeated ring wrap)");
    return 0;
}

int main(void)
{
    return check_steps() || check_crc() || check_average();
}
