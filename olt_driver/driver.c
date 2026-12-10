#include "common.h"
#include "xram_layout.h"

/* CRC в хвосте защищает весь образ; при SWAP=1 MOVX обращается к Flash.
 * Рабочие данные и стек standalone-драйвера остаются в IDATA. */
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
#define BAD_IMAGE_CRC 0x83u
#define BAD_IMAGE_RANGE 0x84u
#define BOARD_FLASH_START 0x08000UL
#define BOARD_FLASH_LIMIT 0x20000UL
#define REQUIRED_ERASED_BLOCKS 0x03u

__sfr __at (0x98) S0CON;
__sfr __at (0x99) S0BUF;
__sfr __at (0x86) DRIVER_WDTREL;
__sfr __at (0xB2) SYSCON1;
__sfr __at (0xFA) P6;
__sbit __at (0x98) RI0;
__sbit __at (0x99) TI0;
__sbit __at (0x9C) REN0;
__sbit __at (0xAE) DRIVER_WDT;
__sbit __at (0xBE) DRIVER_SWDT;

static __data uint8_t saved_bank;
static __data uint8_t erased_required_blocks;
static __data uint16_t checksum;
static __data uint16_t flash_offset;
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

static uint8_t flash_read(void)
{
    volatile uint8_t delay = 192u;

    while (--delay != 0u) {
    }
    return *(volatile __xdata uint8_t *)flash_offset;
}

static void flash_command(uint8_t value)
{
    *(volatile __xdata uint8_t *)0xAAAu = value;
}

static void flash_unlock(void)
{
    flash_command(0xAAu);
    *(volatile __xdata uint8_t *)0x555u = 0x55u;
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

static void watchdog_feed(void)
{
    DRIVER_WDTREL = 0x80u;
    DRIVER_WDT = 1u;
    DRIVER_SWDT = 1u;
}

static uint16_t flash_image_crc(void)
{
    uint8_t bank;
    uint16_t crc = 0xFFFFu;

    /* Два 16-битных обхода покрывают те же 96 КиБ без long-адресации. */
    flash_offset = 0x8000u;
    for (bank = 0u; bank < 2u; ++bank) {
        select_bank(bank);
        do {
            crc = crc_update(crc, flash_read());
            if (((uint8_t)flash_offset & 0x1Fu) == 0x1Fu) {
                watchdog_feed();
            }
        } while (++flash_offset != 0u);
    }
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

/* Единственная плата использует байтовую шину и блоки 3/4. Команды
 * идут в bank 0, опрос и проверка — в банк адресуемого блока. */
static uint8_t flash_wait(uint8_t expected, uint8_t erase, uint16_t limit)
{
    uint8_t first;
    uint8_t second;

    do {
        watchdog_feed();
        first = flash_read();
        second = flash_read();
        if (erase && !(second & 0x08u)) {
            continue;
        }
        if (second & 0x20u) {
            /* DQ5 требует именно двух свежих чтений DQ6. */
            first = flash_read();
            second = flash_read();
            if ((first ^ second) & 0x40u) {
                break;
            }
        } else if ((first ^ second) & 0x40u) {
            continue;
        }
        if ((second & 0x80u) == expected) {
            return M29F200_OK;
        }
        break;
    } while (--limit);
    return !limit ? M29F200_TIMEOUT
        : erase ? M29F200_ERASE_ERROR : M29F200_PROGRAM_ERROR;
}

static uint8_t flash_operation(uint8_t bank, uint8_t value, uint8_t erase)
{
    uint8_t result;

    select_bank(0u);
    flash_command(0xF0u);
    flash_unlock();
    if (erase) {
        flash_command(0x80u);
        flash_unlock();
    } else {
        flash_command(0xA0u);
    }
    select_bank(bank);
    *(volatile __xdata uint8_t *)flash_offset = erase ? 0x30u : value;
    result = flash_wait(erase ? 0x80u : value & 0x80u, erase,
        erase ? 0xFFFFu : 1024u);
    if (result == M29F200_OK && flash_read() != (erase ? 0xFFu : value)) {
        result = M29F200_VERIFY_ERROR;
    }
    select_bank(0u);
    flash_command(0xF0u);
    return result;
}

static uint8_t handle_request(uint8_t command, uint8_t count)
{
    uint8_t result;
    uint8_t index;
    uint8_t bank = request[1];
    uint8_t block_mask = bank ? 2u : 1u;

    flash_offset = ((uint16_t)request[2] << 8) | request[3];
    if (command == ERASE_CMD && !count) {
        if ((bank == 0u && flash_offset == 0x8000u)
                || (bank == 1u && !flash_offset)) {
            result = flash_operation(bank, 0u, 1u);
            if (!result) {
                erased_required_blocks |= block_mask;
            }
            return result;
        }
        return M29F200_INVALID_ARGUMENT;
    }
    if (command != PROGRAM_CMD || !count || bank > 1u
            || (!bank && flash_offset < 0x8000u)
            || (bank == 1u && flash_offset > (uint16_t)(0u - count))
            || !(erased_required_blocks & block_mask)) {
        return M29F200_INVALID_ARGUMENT;
    }
    if (bank == 0u
            && count > (uint16_t)(0u - flash_offset)
            && (erased_required_blocks & 0x03u) != 0x03u) {
        return M29F200_INVALID_ARGUMENT;
    }
    for (index = 0u; index < count; ++index) {
        /* Кадр может пересечь границу банков; оба блока должны быть стёрты. */
        if (!(erased_required_blocks & (bank ? 2u : 1u))) {
            return M29F200_INVALID_ARGUMENT;
        }
        result = flash_operation(bank, request[5u + index], 0u);
        if (result) {
            return result;
        }
        if (++flash_offset == 0u) {
            ++bank;
        }
    }
    return M29F200_OK;
}

static uint8_t finish_request(uint8_t count)
{
    uint16_t expected_crc;

    if (count != 2u || (request[1] | request[2] | request[3]) != 0u) {
        return M29F200_INVALID_ARGUMENT;
    }
    if (erased_required_blocks != REQUIRED_ERASED_BLOCKS) {
        return BAD_IMAGE_RANGE;
    }
    expected_crc = ((uint16_t)request[5] << 8) | request[6];
    return flash_image_crc() == expected_crc ? M29F200_OK : BAD_IMAGE_CRC;
}

void OltDriver_Run(void)
{
    uint16_t received_checksum;
    uint8_t command;
    uint8_t count;
    uint8_t result;

    saved_bank = P6 & 1u;
    erased_required_blocks = 0u;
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
    select_bank(0u);
    flash_unlock();
    flash_command(0x90u);
    flash_offset = 0u;
    request[0] = flash_read();
    flash_offset = 2u;
    request[1] = flash_read();
    flash_command(0xF0u);
    if (request[0] != 0x01u || request[1] != 0x57u) {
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
        if (command == FINISH_CMD) {
            result = finish_request(count);
            reply(command, result);
            if (result == M29F200_OK) {
                wait_for_reset();
            }
            continue;
        }
        if ((SYSCON1 & 0x06u) != 0x06u) {
            reply(command, BAD_MODE);
            wait_for_reset();
        }
        result = handle_request(command, count);
        reply(command, result);
        if (result >= M29F200_TIMEOUT && result <= M29F200_VERIFY_ERROR) {
            wait_for_reset();
        }
    }
}
