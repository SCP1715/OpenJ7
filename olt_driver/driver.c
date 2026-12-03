#include "common.h"
#include "xram_layout.h"

/* Маркер в хвосте образа не даёт прошивке запустить неполный драйвер. */
__code __at (OPENJ7_XRAM_BOOT_MARKER_ADDRESS) const uint8_t
    OltDriver_Image_Marker[2] = {
        OPENJ7_XRAM_BOOT_MARKER_FIRST,
        OPENJ7_XRAM_BOOT_MARKER_SECOND
    };

/* При SWAP=1 MOVX обращается к Flash. Данные библиотеки живут в IDATA. */
#undef OPENJ7_XDATA
#define OPENJ7_XDATA __idata
#include "flash_m29f200.h"

#define REQUEST_MARK 0xA5u
#define RESPONSE_MARK 0xA6u
#define MAX_PAYLOAD 32u
#define PROGRAM_CMD 1u
#define ERASE_CMD 2u
#define FINISH_CMD 3u
#define BAD_CRC 0x80u
#define BAD_DEVICE 0x81u
#define BAD_MODE 0x82u
#define BOARD_FLASH_LIMIT 0x20000UL

__sfr __at (0x98) S0CON;
__sfr __at (0x99) S0BUF;
__sfr __at (0xB2) SYSCON1;
__sfr __at (0xFA) P6;
__sbit __at (0x98) RI0;
__sbit __at (0x99) TI0;
__sbit __at (0x9C) REN0;

static __data uint8_t saved_bank;
static __data uint16_t checksum;
static __idata M29F200_Bus flash;
static __idata uint8_t request[5u + MAX_PAYLOAD];

void OltDriver_Run(void);

void OltDriver_Entry(void) __naked
{
    __asm
        clr  0xAF
        anl  0xD0,#0xE7
        mov  0x81,#0x9F
        ljmp _OltDriver_Run
    __endasm;
}

static void select_bank(uint8_t bank)
{
    if (bank != 0u) {
        P6 |= 1u;
    } else {
        P6 &= (uint8_t)~1u;
    }
}

static void wait_for_reset(void)
{
    select_bank(saved_bank);
    /* SWAP остаётся установлен. В XRAM Mode счётчик WDT возобновляется. */
    __asm
        anl 0xB2,#0xFB
        orl 0xB2,#0x80
        orl 0xB2,#0x40
    001$:
        sjmp 001$
    __endasm;
}

static void wait_for_uart(uint8_t mask)
{
    uint16_t remaining = 0xFFFFu;
    while ((S0CON & mask) == 0u) {
        if (--remaining == 0u) {
            wait_for_reset();
        }
    }
}

static uint8_t receive_byte(void)
{
    wait_for_uart(1u);
    RI0 = 0;
    return S0BUF;
}

static void send_byte(uint8_t value)
{
    TI0 = 0;
    S0BUF = value;
    wait_for_uart(2u);
}

static uint16_t crc_update(uint16_t crc, uint8_t byte)
{
    uint8_t bit = 8u;
    crc ^= (uint16_t)byte << 8;
    do {
        crc = (crc & 0x8000u) != 0u
            ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
    } while (--bit != 0u);
    return crc;
}

static void receive_fields(uint8_t index, uint8_t end)
{
    while (index < end) {
        uint8_t byte = receive_byte();
        request[index++] = byte;
        checksum = crc_update(checksum, byte);
    }
}

static void reply(uint8_t command, uint8_t status)
{
    uint16_t crc = crc_update(crc_update(crc_update(0xFFFFu,
        RESPONSE_MARK), command), status);
    REN0 = 0; /* Эхо K-Line не должно остаться в очереди приёма. */
    send_byte(RESPONSE_MARK);
    send_byte(command);
    send_byte(status);
    send_byte((uint8_t)(crc >> 8));
    send_byte((uint8_t)crc);
    RI0 = 0;
    REN0 = 1;
}

static uint8_t flash_read(uint32_t address)
{
    uint8_t bank = (uint8_t)(address >> 16);
    uint16_t offset = (uint16_t)address;
    volatile uint8_t delay = 192u;

    select_bank(bank);
    /* Ограничение в 65535 опросов должно покрывать длительное стирание. */
    while (--delay != 0u) {
    }
    /* Autoselect использует слово 1, в режиме x8 это адрес байта 2. */
    if (bank == 0u && offset == 1u) {
        offset = 2u;
    }
    return *(volatile __xdata uint8_t *)offset;
}

static void flash_write(uint32_t address, uint8_t value)
{
    uint8_t bank = (uint8_t)(address >> 16);
    uint16_t offset = (uint16_t)address;

    select_bank(bank);
    /* Транслируем адреса команд библиотеки в byte-mode адреса микросхемы. */
    if (bank == 0u) {
        if (offset == 0x555u) {
            offset = 0xAAAu;
        } else if (offset == 0x2AAu) {
            offset = 0x555u;
        }
    }
    *(volatile __xdata uint8_t *)offset = value;
}

static uint8_t handle_request(uint8_t command, uint8_t count, uint32_t address)
{
    uint8_t result;
    uint8_t index;

    if (command == ERASE_CMD && count == 0u) {
        if (address == 0x08000UL || address == 0x10000UL) {
            return (uint8_t)M29F200_Erase_Block(&flash,
                address == 0x08000UL ? 3u : 4u, 0xFFFFu);
        }
        return M29F200_INVALID_ARGUMENT;
    }
    /* Адрес пришёл в трёх байтах, поэтому сложение с count не переполняется. */
    if (command != PROGRAM_CMD || count == 0u
            || address + count > BOARD_FLASH_LIMIT) {
        return M29F200_INVALID_ARGUMENT;
    }
    for (index = 0u; index < count; ++index) {
        result = (uint8_t)M29F200_Program_Byte(&flash, address++,
            request[5u + index], 1024u);
        if (result != M29F200_OK) {
            return result;
        }
    }
    return M29F200_OK;
}

void OltDriver_Run(void)
{
    uint16_t received_checksum;
    uint32_t address;
    uint8_t command;
    uint8_t count;
    uint8_t result;

    saved_bank = P6 & 1u;
    RI0 = 0;
    if ((SYSCON1 & 0x03u) == 0x03u) {
        /* PRGEN0 разрешает штатный Programming Mode. SWAP уже установлен. */
        __asm
            orl 0xB2,#0x84
            orl 0xB2,#0x40
            nop
            nop
        __endasm;
    }
    if ((SYSCON1 & 0x07u) != 0x07u) {
        reply(0u, BAD_MODE);
        wait_for_reset();
    }
    result = (uint8_t)M29F200_Read_ID(&flash, &request[0], &request[1]);
    if (result != M29F200_OK || request[0] != 0x01u || request[1] != 0x57u) {
        reply(0u, BAD_DEVICE);
        wait_for_reset();
    }
    reply(0u, M29F200_OK);

    for (;;) {
        if (receive_byte() != REQUEST_MARK) {
            wait_for_reset();
        }
        checksum = crc_update(0xFFFFu, REQUEST_MARK);
        receive_fields(0u, 5u);
        command = request[0];
        count = request[4];
        if (count > MAX_PAYLOAD) {
            reply(command, M29F200_INVALID_ARGUMENT);
            wait_for_reset();
        }
        receive_fields(5u, (uint8_t)(count + 5u));
        received_checksum = (uint16_t)receive_byte() << 8;
        received_checksum |= receive_byte();
        if (received_checksum != checksum) {
            reply(command, BAD_CRC);
            continue;
        }
        address = ((uint32_t)request[1] << 16)
            | ((uint16_t)request[2] << 8) | request[3];
        if (command == FINISH_CMD && count == 0u && address == 0u) {
            reply(command, M29F200_OK);
            wait_for_reset();
        }
        if ((SYSCON1 & 0x06u) != 0x06u) {
            reply(command, BAD_MODE);
            wait_for_reset();
        }
        result = handle_request(command, count, address);
        reply(command, result);
        if (result >= M29F200_TIMEOUT && result <= M29F200_VERIFY_ERROR) {
            wait_for_reset();
        }
    }
}

#include "flash_m29f200_bound.inc"
