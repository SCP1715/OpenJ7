#include "flash_m29f200.h"

#define M29F200_UNLOCK_1 0x0555UL
#define M29F200_UNLOCK_2 0x02AAUL
#define M29F200_DQ3 0x08u
#define M29F200_DQ5 0x20u
#define M29F200_DQ6 0x40u
#define M29F200_DQ7 0x80u
#define M29F200_BOOT_BLOCK_END 0x08000UL

/* Драйвер синхронный; XDATA-буферы исключают generic-pointer runtime SDCC. */
static OPENJ7_XDATA uint32_t m29f200_block_start;
static OPENJ7_XDATA uint32_t m29f200_block_size;

static uint8_t m29f200_bus_valid(
    const volatile OPENJ7_XDATA M29F200_Bus *bus)
{
    return bus != 0 && bus->read_byte != 0 && bus->write_byte != 0;
}

uint8_t M29F200_Get_Block_Info(uint8_t block,
    uint32_t OPENJ7_XDATA *start, uint32_t OPENJ7_XDATA *size)
{
    static OPENJ7_CODE_CONST const uint32_t starts[M29F200_BLOCK_COUNT] = {
        0x00000UL, 0x04000UL, 0x06000UL, 0x08000UL,
        0x10000UL, 0x20000UL, 0x30000UL
    };
    static OPENJ7_CODE_CONST const uint32_t sizes[M29F200_BLOCK_COUNT] = {
        0x04000UL, 0x02000UL, 0x02000UL, 0x08000UL,
        0x10000UL, 0x10000UL, 0x10000UL
    };

    if (block >= M29F200_BLOCK_COUNT || start == 0 || size == 0) {
        return 0u;
    }
    *start = starts[block];
    *size = sizes[block];
    return 1u;
}

void M29F200_Reset(const volatile OPENJ7_XDATA M29F200_Bus *bus)
{
    if (m29f200_bus_valid(bus) != 0u) {
        bus->write_byte(M29F200_UNLOCK_1, 0xF0u);
    }
}

static void m29f200_unlock(
    const volatile OPENJ7_XDATA M29F200_Bus *bus)
{
    bus->write_byte(M29F200_UNLOCK_1, 0xAAu);
    bus->write_byte(M29F200_UNLOCK_2, 0x55u);
}

static M29F200_Result m29f200_wait_ready(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint32_t address, uint8_t expected_dq7, uint8_t erase,
    uint16_t poll_limit)
{
    uint8_t first;
    uint8_t second;
    uint8_t check;
    uint8_t final_check;
    uint16_t poll;

    for (poll = 0u; poll < poll_limit; ++poll) {
        first = bus->read_byte(address);
        second = bus->read_byte(address);

        if (erase != 0u && (second & M29F200_DQ3) == 0u) {
            continue;
        }
        if ((second & M29F200_DQ5) != 0u) {
            check = bus->read_byte(address);
            final_check = bus->read_byte(address);
            if (((check ^ final_check) & M29F200_DQ6) != 0u) {
                return erase != 0u
                    ? M29F200_ERASE_ERROR : M29F200_PROGRAM_ERROR;
            }
            if ((final_check & M29F200_DQ7) == expected_dq7) {
                return M29F200_OK;
            }
            return erase != 0u
                ? M29F200_ERASE_ERROR : M29F200_PROGRAM_ERROR;
        }
        if (((first ^ second) & M29F200_DQ6) != 0u) {
            continue;
        }

        if ((second & M29F200_DQ7) == expected_dq7) {
            return M29F200_OK;
        }
        return erase != 0u
            ? M29F200_ERASE_ERROR : M29F200_PROGRAM_ERROR;
    }
    return M29F200_TIMEOUT;
}

M29F200_Result M29F200_Read_ID(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint8_t OPENJ7_XDATA *manufacturer,
    uint8_t OPENJ7_XDATA *device)
{
    if (m29f200_bus_valid(bus) == 0u || manufacturer == 0 || device == 0) {
        return M29F200_INVALID_ARGUMENT;
    }

    m29f200_unlock(bus);
    bus->write_byte(M29F200_UNLOCK_1, 0x90u);
    *manufacturer = bus->read_byte(0u);
    *device = bus->read_byte(1u);
    M29F200_Reset(bus);
    return M29F200_OK;
}

M29F200_Result M29F200_Program_Byte(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint32_t address, uint8_t value, uint16_t poll_limit)
{
    M29F200_Result result;

    if (address >= M29F200_CAPACITY_BYTES || poll_limit == 0u
            || m29f200_bus_valid(bus) == 0u) {
        return M29F200_INVALID_ARGUMENT;
    }
    /* Блоки 0–2 (0x00000–0x07FFF) содержат загрузочный сектор. */
    if (address < M29F200_BOOT_BLOCK_END) {
        return M29F200_PROTECTED_BLOCK;
    }

    M29F200_Reset(bus);
    m29f200_unlock(bus);
    bus->write_byte(M29F200_UNLOCK_1, 0xA0u);
    bus->write_byte(address, value);
    result = m29f200_wait_ready(bus, address,
        (uint8_t)(value & M29F200_DQ7), 0u, poll_limit);
    if (result == M29F200_OK && bus->read_byte(address) != value) {
        result = M29F200_VERIFY_ERROR;
    }
    M29F200_Reset(bus);
    return result;
}

M29F200_Result M29F200_Erase_Block(
    const volatile OPENJ7_XDATA M29F200_Bus *bus,
    uint8_t block, uint16_t poll_limit)
{
    M29F200_Result result;

    if (poll_limit == 0u || block >= M29F200_BLOCK_COUNT
            || m29f200_bus_valid(bus) == 0u) {
        return M29F200_INVALID_ARGUMENT;
    }
    /* Block 0: 16 KiB; blocks 1–2: по 8 KiB. */
    if (block < 3u) {
        return M29F200_PROTECTED_BLOCK;
    }
    if (M29F200_Get_Block_Info(block, &m29f200_block_start,
            &m29f200_block_size) == 0u) {
        return M29F200_INVALID_ARGUMENT;
    }

    M29F200_Reset(bus);
    m29f200_unlock(bus);
    bus->write_byte(M29F200_UNLOCK_1, 0x80u);
    m29f200_unlock(bus);
    bus->write_byte(m29f200_block_start, 0x30u);
    result = m29f200_wait_ready(bus, m29f200_block_start, M29F200_DQ7, 1u,
        poll_limit);
    if (result == M29F200_OK
            && bus->read_byte(m29f200_block_start) != 0xFFu) {
        result = M29F200_VERIFY_ERROR;
    }
    M29F200_Reset(bus);
    (void)m29f200_block_size;
    return result;
}
