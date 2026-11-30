#include "../src/olt.c"

/* Отдельный entrypoint не увеличивает ROM обычного bench/smoke. */
int main(void)
{
    uint16_t length;
    uint16_t index;
    uint16_t capture;
    uint8_t sum;
    uint8_t value;
    uint8_t expected;
    static OPENJ7_CODE_CONST const uint8_t ready[12] = {
        0x80u, 0x10u, 0xF1u, 8u, 0x70u, 0x71u, 0u,
        OLT_STATUS_BOOTLOADER_READY, 0xF4u, 0u, 0x0Bu, 0xF0u
    };
    static OPENJ7_CODE_CONST const uint8_t failed[8] = {
        0x85u, 0xF1u, 0x10u, 0x7Fu, 0x30u, 0x71u, 0u, 0u
    };

    for (length = 0u; length < 4u; ++length) {
        if (olt_checksum_valid(length) != 0u) {
            return 1;
        }
    }
    for (length = 4u; length <= 260u; ++length) {
        sum = 0u;
        for (index = 0u; index < length - 1u; ++index) {
            value = (uint8_t)(index * 73u + length);
            olt_rx_frame[index] = value;
            sum = (uint8_t)(sum + value);
        }
        olt_rx_frame[length - 1u] = sum;
        if (olt_checksum_valid(length) == 0u) {
            return 2;
        }
        ++olt_rx_frame[length - 1u];
        if (olt_checksum_valid(length) != 0u) {
            return 3;
        }
    }
    for (capture = 0u; capture < 256u; ++capture) {
        OLT_Init();
        if (olt_queue_boot_reply((uint8_t)capture, 1u, 0xFFu) == 0u) {
            return 4;
        }
        sum = 0u;
        for (index = 0u; index < 12u; ++index) {
            expected = index == 6u ? (uint8_t)capture : ready[index];
            sum = (uint8_t)(sum + expected);
            if (OLT_Tx_Try_Pop(&value) == 0u || value != expected) {
                return 5;
            }
        }
        if (OLT_Tx_Try_Pop(&value) == 0u || value != sum
                || OLT_Tx_Try_Pop(&value) != 0u) {
            return 6;
        }
        if (olt_queue_boot_reply((uint8_t)capture, 0u,
                (uint8_t)(capture ^ 0xA5u)) == 0u) {
            return 7;
        }
        sum = 0u;
        for (index = 0u; index < 8u; ++index) {
            expected = index == 6u ? (uint8_t)capture
                : index == 7u ? (uint8_t)(capture ^ 0xA5u) : failed[index];
            sum = (uint8_t)(sum + expected);
            if (OLT_Tx_Try_Pop(&value) == 0u || value != expected) {
                return 8;
            }
        }
        if (OLT_Tx_Try_Pop(&value) == 0u || value != sum
                || OLT_Tx_Try_Pop(&value) != 0u) {
            return 9;
        }
    }
    if (olt_queue_boot_reply(255u, 255u, 0u) == 0u
            || olt_queue_boot_reply(255u, 255u, 0u) != 0u) {
        return 10;
    }
    return 0;
}
