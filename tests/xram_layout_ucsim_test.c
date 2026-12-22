#define OPENJ7_XRAM_BOOTLOADER
#include "../src/xram_bootloader.c"

/* Последний байт staging переживает повторный вход через вектор сброса.
 * Сценарий uCsim обнуляет его только перед первым запуском. */
static __xdata __at (OPENJ7_XRAM_STAGING_END - 1u) volatile uint8_t session;

#define XRAM_BYTE(address) (*(volatile __xdata uint8_t *)(address))

static uint8_t test_pattern(uint16_t address)
{
    return (uint8_t)(address ^ (address >> 8));
}

static uint8_t feed_write_header(uint16_t address, uint8_t count)
{
    uint8_t length = (uint8_t)(count + 5u);
    uint8_t high = (uint8_t)(address >> 8);
    uint8_t low = (uint8_t)address;

    xram_receive_byte(0x80u);
    xram_receive_byte(0x10u);
    xram_receive_byte(0xF1u);
    xram_receive_byte(length);
    xram_receive_byte(OLT_SERVICE_RAM_WRITE);
    xram_receive_byte(0u);
    xram_receive_byte(high);
    xram_receive_byte(low);
    xram_receive_byte(count);
    return (uint8_t)(0x80u + 0x10u + 0xF1u + length
        + OLT_SERVICE_RAM_WRITE + high + low + count);
}

int main(void)
{
    uint16_t address;
    uint16_t end;
    uint8_t count;
    uint8_t checksum;
    uint8_t byte;

    if (session != 0u) {
        uint16_t expected_size = session == 1u
            ? (OPENJ7_XRAM_BOOT_SIZE / XRAM_BOOT_WRITE_MAX_COUNT) * XRAM_BOOT_WRITE_MAX_COUNT
            : OPENJ7_XRAM_BOOT_SIZE;

        if (XramBootloader_Is_Receiving()
                || XRAM_BOOT_STATE[BOOT_RX_STATE] != 0u
                || xram_image_size() != expected_size
                || XRAM_BYTE(OPENJ7_XRAM_BOOT_END) != 0xA1u
                || XRAM_BYTE(OPENJ7_XRAM_OLT_RX_START) != 0xA2u
                || XRAM_BYTE(OPENJ7_XRAM_OLT_TX_START - 1u) != 0xA3u
                || XRAM_BYTE(OPENJ7_XRAM_OLT_TX_START) != 0xA4u
                || XRAM_BYTE(OPENJ7_XRAM_OLT_END - 1u) != 0xA5u
                || XRAM_BYTE(0xFE00u) != 0xA6u) {
            return 5;
        }
        if (session == 2u) {
            return 0;
        }
    }
    XRAM_BYTE(OPENJ7_XRAM_BOOT_STATE) = 0xFFu;
    XramBootloader_Init();
    if (XramBootloader_Is_Receiving() != 0u) {
        return 6;
    }

    XRAM_BYTE(OPENJ7_XRAM_BOOT_START) = 0xFFu;
    XRAM_BYTE(OPENJ7_XRAM_BOOT_END - 1u) = 0xFFu;
    XRAM_BYTE(OPENJ7_XRAM_BOOT_END) = 0xA1u;
    XRAM_BYTE(OPENJ7_XRAM_OLT_RX_START) = 0xA2u;
    XRAM_BYTE(OPENJ7_XRAM_OLT_TX_START - 1u) = 0xA3u;
    XRAM_BYTE(OPENJ7_XRAM_OLT_TX_START) = 0xA4u;
    XRAM_BYTE(OPENJ7_XRAM_OLT_END - 1u) = 0xA5u;
    XRAM_BYTE(0xFE00u) = 0xA6u;
    XramBootloader_Arm();
    if (XramBootloader_Is_Receiving() == 0u || xram_image_size() != 0u
            || XRAM_BYTE(OPENJ7_XRAM_BOOT_START) != 0xFFu
            || XRAM_BYTE(OPENJ7_XRAM_BOOT_END - 1u) != 0xFFu) {
        return 1;
    }

    address = OPENJ7_XRAM_BOOT_START;
    while (address < OPENJ7_XRAM_BOOT_END) {
        end = (uint16_t)(address + XRAM_BOOT_WRITE_MAX_COUNT);
        if (end >= OPENJ7_XRAM_BOOT_END) {
            end = OPENJ7_XRAM_BOOT_END;
            /* Начало последнего чанка допустимо, выход на один байт — нет. */
            if (session == 0u) {
                session = 1u;
                feed_write_header(address, (uint8_t)(end - address + 1u));
                return 2;
            }
        }
        count = (uint8_t)(end - address);
        checksum = feed_write_header(address, count);
        while (address != end) {
            byte = test_pattern(address++);
            checksum = (uint8_t)(checksum + byte);
            xram_receive_byte(byte);
        }
        xram_receive_byte(checksum);
        if (xram_image_size() != end - OPENJ7_XRAM_BOOT_START) {
            return 3;
        }
    }

    for (address = OPENJ7_XRAM_BOOT_START; address < OPENJ7_XRAM_BOOT_END;
            ++address) {
        if (XRAM_BYTE(address) != test_pattern(address)) {
            return 4;
        }
    }
    session = 2u;
    feed_write_header(OPENJ7_XRAM_BOOT_END, 1u);
    return 7; /* Ошибочный кадр обязан дойти до WDT. */
}
